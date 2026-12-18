import math
import os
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


RAMP_RGBA = {
    name: [hex_to_rgb(c) + (255,) for c in cols]
    for name, cols in PALETTE.items()
}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def C(ramp, idx):
    return RAMP_RGBA[ramp][idx]


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[int(x), int(y)] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[int(x), int(y)]
        return (0, 0, 0, 0)

    def rect(self, x0, y0, x1, y1, col):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.set(x, y, col)

    def hline(self, x0, x1, y, col):
        for x in range(int(x0), int(x1) + 1):
            self.set(x, y, col)

    def vline(self, x, y0, y1, col):
        for y in range(int(y0), int(y1) + 1):
            self.set(x, y, col)

    def ellipse(self, cx, cy, rx, ry, col):
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, col)


def sample_spine(control_pts, steps_per_seg=24):
    samples = []
    for i in range(len(control_pts) - 1):
        x0, y0, r0 = control_pts[i]
        x1, y1, r1 = control_pts[i + 1]
        for s in range(steps_per_seg + (1 if i == len(control_pts) - 2 else 0)):
            t = s / float(steps_per_seg)
            samples.append((
                x0 + (x1 - x0) * t,
                y0 + (y1 - y0) * t,
                r0 + (r1 - r0) * t,
            ))
    return samples


def build_crook_lantern():
    cv = PixelCanvas(32, 48)

    # 1. Soft opaque contact shadow under sawn block
    cv.ellipse(16.8, 43.6, 12.2, 2.7, C("pavement", 0))
    cv.ellipse(15.8, 43.2, 10.8, 2.1, C("ink", 0))

    # 2. Sawn wooden block in 3/4 top-down perspective (top plane y:31..38, front face y:38..44)
    def top_bounds(y):
        if y == 31:
            return (7, 23)
        if y == 32:
            return (5, 25)
        if 33 <= y <= 36:
            return (4, 26)
        if y == 37:
            return (5, 25)
        if y == 38:
            return (7, 23)
        return None

    def block_bottom(x):
        if 7 <= x <= 23:
            return 44
        if x in (5, 6, 24, 25):
            return 43
        if x in (4, 26):
            return 41
        return -1

    block_pts = set()
    top_pts = set()
    for y in range(31, 39):
        b = top_bounds(y)
        if b:
            for x in range(b[0], b[1] + 1):
                top_pts.add((x, y))
                block_pts.add((x, y))
    for x in range(4, 27):
        yb = block_bottom(x)
        ys = 33 if x in (4, 26) else (32 if x in (5, 6, 24, 25) else 31)
        for y in range(ys, yb + 1):
            block_pts.add((x, y))

    for (x, y) in sorted(block_pts):
        is_outer = any(
            (x + dx, y + dy) not in block_pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            cv.set(x, y, C("wood", 0))
            continue

        if (x, y) in top_pts:
            # Front bevel transition between sawn top plane and front bark face
            is_front_bevel = (
                (y == 38 and 7 <= x <= 23)
                or (y == 37 and x in (5, 6, 24, 25))
            )
            if is_front_bevel:
                if 17 <= x <= 20:
                    cv.set(x, y, C("cream", 5))
                elif x <= 18:
                    cv.set(x, y, C("cedar", 6))
                else:
                    cv.set(x, y, C("cedar", 4))
                continue

            # Sawn timber end-grain / planed top with growth-ring arcs + warm lantern light pool
            rd = math.hypot((x - 14.5) * 0.56, (y - 34.6) * 1.32)
            col = C("cedar", 5) if x < 15 else C("cedar", 4)
            if 1.4 <= rd <= 2.0 or 3.3 <= rd <= 3.9:
                col = C("cedar", 4) if x < 14 else C("cedar", 3)
            elif 0.6 <= rd < 1.4 or 2.2 <= rd <= 2.9:
                col = C("cream", 4) if x < 16 else C("cedar", 5)

            # Warm light pool directly under the amber lantern
            ld = math.hypot((x - 18.8) * 0.75, (y - 35.0) * 1.2)
            if ld <= 1.6:
                col = C("cream", 5)
            elif ld <= 2.9:
                col = C("cedar", 6)

            # Root shadow around hazel branch base
            bd = math.hypot((x - 9.0) * 0.85, (y - 34.4) * 1.15)
            if bd <= 3.2:
                col = C("wood", 3) if bd <= 2.1 else C("cedar", 3)

            cv.set(x, y, col)
        else:
            # Vertical front hewn/bark timber face
            if x in (5, 6):
                col = C("wood", 5) if y < 41 else C("wood", 4)
            elif x in (24, 25):
                col = C("wood", 2) if x == 24 else C("wood", 1)
            else:
                if y == 39:
                    col = C("wood", 4) if 17 <= x <= 20 else C("wood", 2)
                else:
                    if x <= 11:
                        col = C("wood", 4)
                    elif x <= 19:
                        col = C("wood", 3)
                    else:
                        col = C("wood", 2)
                    # Bark fissures and plates
                    if x in (8, 13, 17, 21):
                        col = C("wood", 2) if x < 15 else C("wood", 1)
                    elif x in (9, 10) and y in (40, 41, 42):
                        col = C("wood", 5)
                    elif 18 <= x <= 19 and y in (40, 41):
                        col = C("wood", 4)
            cv.set(x, y, col)

    # Small sawn kerf check-notch on front edge of block
    cv.set(14, 38, C("cedar", 3))
    cv.set(14, 39, C("wood", 1))
    cv.set(14, 40, C("wood", 1))

    # 3. Bright half-round copper reflector (3/4 top hood + gleaming concave shell)
    refl_pts = set()
    # Top 3/4 half-round dome plane (y: 8..13, x: 13..27)
    for y in range(8, 14):
        for x in range(13, 28):
            dx = (x - 20.0) / 7.2
            dy = (y - 12.2) / 4.2
            if dx * dx + dy * dy <= 1.0:
                refl_pts.add((x, y))
    # Concave half-cylinder body & curved bottom skirt (y: 12..28, x: 12..28)
    for y in range(12, 29):
        for x in range(12, 29):
            if y <= 25:
                if 12 <= x <= 28:
                    if not (x == 28 and y in (12, 25)) and not (x == 12 and y in (12, 25)):
                        refl_pts.add((x, y))
            else:
                dx = (x - 20.0) / 7.6
                dy = (y - 25.0) / 3.2
                if dx * dx + dy * dy <= 1.0:
                    refl_pts.add((x, y))

    for (x, y) in sorted(refl_pts):
        is_outer = any(
            (x + dx, y + dy) not in refl_pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            cv.set(x, y, C("aka", 0))
            continue

        # Top 3/4 hood surface of half-round copper reflector
        if y <= 12:
            if x <= 17 and y <= 10:
                col = C("aka", 7)
            elif x <= 21:
                col = C("aka", 6)
            elif x <= 24:
                col = C("aka", 5)
            else:
                col = C("aka", 4)
            if y == 12 and 15 <= x <= 25:
                col = C("aka", 3)
            cv.set(x, y, col)
        else:
            # Concave inner copper bowl catching amber flame light + rolled outer rims
            if x == 13:
                col = C("aka", 6) if y < 21 else C("aka", 5)
            elif x == 14:
                col = C("orange", 4) if 15 <= y <= 23 else C("aka", 5)
            elif 15 <= x <= 22:
                col = C("orange", 5) if 16 <= y <= 23 else C("aka", 5)
            elif x == 23:
                col = C("orange", 5) if 15 <= y <= 24 else C("orange", 4)
            elif x == 24:
                col = C("aka", 7) if 15 <= y <= 23 else C("aka", 6)
            elif x == 25:
                col = C("aka", 6) if 14 <= y <= 24 else C("aka", 5)
            elif x == 26:
                col = C("aka", 4) if y < 24 else C("aka", 3)
            else:  # x == 27 rolled front-right copper rim
                col = C("aka", 5) if y < 20 else C("aka", 4)

            if y >= 26:
                col = C("aka", 4) if x < 21 else C("aka", 3)
            cv.set(x, y, col)

    # Copper rivets along rolled right reflector wing
    for ry in (15, 19, 23):
        cv.set(26, ry, C("aka", 7))
        cv.set(26, ry + 1, C("aka", 2))

    # 4. Amber lantern suspended inside the copper reflector (x: 14..23, y: 8..27)
    # Iron suspension ring at top
    cv.set(18, 8, C("kuro", 0))
    cv.set(19, 8, C("kuro", 5))
    cv.set(20, 8, C("kuro", 0))
    cv.set(18, 9, C("kuro", 4))
    cv.set(20, 9, C("kuro", 1))

    # 3/4 tiered iron lantern cap (y: 10..14)
    cv.hline(17, 20, 10, C("kuro", 0))
    cv.set(18, 10, C("kuro", 5))
    cv.set(19, 10, C("kuro", 3))

    cap_rows = {
        11: [0, 5, 6, 4, 2, 0],            # x: 16..21
        12: [0, 5, 6, 5, 4, 3, 2, 0],      # x: 15..22
        13: [0, 4, 5, 4, 3, 3, 2, 1, 1, 0],  # x: 14..23
    }
    for y, shades in cap_rows.items():
        x_start = 16 if y == 11 else (15 if y == 12 else 14)
        for i, s in enumerate(shades):
            cv.set(x_start + i, y, C("kuro", s))

    # Under-brim collar catching warm amber glow
    cv.hline(15, 22, 14, C("kuro", 0))
    for x in range(17, 21):
        cv.set(x, 14, C("orange", 1))

    # Glowing amber glass chamber (x: 15..22, y: 15..24)
    for y in range(15, 25):
        # Outer dark iron frame wires
        wire_col = C("orange", 1) if 18 <= y <= 21 else C("kuro", 0)
        cv.set(15, y, wire_col)
        cv.set(22, y, C("kuro", 0) if y in (15, 24) else C("kuro", 1))
        for x in range(16, 22):
            fd = math.hypot((x - 18.5) * 0.95, (y - 19.8) * 0.72)
            if fd <= 1.15:
                col = C("cream", 6)
            elif fd <= 2.1:
                col = C("yellow", 5)
            elif fd <= 3.1:
                col = C("yellow", 4) if x <= 19 else C("orange", 4)
            else:
                col = C("orange", 3) if y < 23 else C("orange", 2)
            cv.set(x, y, col)

    # Flame tip flicker, glass highlight & subtle protective wire bar
    cv.set(18, 17, C("cream", 6))
    cv.set(16, 16, C("cream", 5))
    cv.set(16, 17, C("yellow", 5))
    cv.set(16, 20, C("orange", 2))
    cv.set(21, 20, C("orange", 2))

    # 3/4 elliptical iron lantern font/base (y: 25..27)
    base_25 = [0, 4, 5, 4, 3, 2, 1, 0]
    base_26 = [0, 3, 4, 3, 2, 1, 1, 0]
    for i, s in enumerate(base_25):
        cv.set(15 + i, 25, C("orange", 2) if i in (3, 4) else C("kuro", s))
    for i, s in enumerate(base_26):
        cv.set(15 + i, 26, C("kuro", s))
    cv.hline(16, 21, 27, C("kuro", 0))

    # 5. Thick bent hazel branch growing from sawn block & cupping reflector/lantern
    main_crook = [
        (9.0, 34.5, 3.2),
        (7.8, 29.5, 3.0),
        (6.0, 23.5, 2.9),
        (5.4, 17.0, 2.8),
        (6.2, 10.5, 2.7),
        (9.2, 5.8, 2.6),
        (14.2, 3.6, 2.4),
        (18.8, 4.4, 2.1),
        (20.6, 7.2, 1.8),
    ]
    cup_spur = [
        (6.8, 25.5, 2.1),
        (9.8, 27.2, 1.8),
        (13.6, 28.0, 1.5),
    ]
    samples = sample_spine(main_crook, 28) + sample_spine(cup_spur, 16)

    branch_pts = {}
    for y in range(1, 37):
        for x in range(2, 25):
            best = None
            best_margin = -999.0
            for (sx, sy, sr) in samples:
                d = math.hypot(x - sx, y - sy)
                if d <= sr and (sr - d) > best_margin:
                    best_margin = sr - d
                    best = (sx, sy, sr, d)
            if best is not None:
                branch_pts[(x, y)] = best

    for (x, y), (sx, sy, sr, d) in branch_pts.items():
        is_outer = any(
            (x + dx, y + dy) not in branch_pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        # Blend root smoothly into sawn block top at y >= 35
        if is_outer and not (y >= 35 and 6 <= x <= 12):
            cv.set(x, y, C("wood", 0))
            continue

        nx = (x - sx) / max(0.5, sr)
        ny = (y - sy) / max(0.5, sr)
        # Top-left directional light + 3/4 top-plane emphasis
        light = (-0.65 * nx) + (-0.76 * ny)

        # Warm amber bounce light on inner underside facing lantern (18.5, 19.5)
        dist_lantern = math.hypot(x - 18.5, y - 19.5)
        toward_lantern = ((18.5 - sx) * nx + (19.5 - sy) * ny) > 0.35

        if toward_lantern and dist_lantern < 12.5 and light < -0.1:
            col = C("floorwood", 4) if dist_lantern < 9.5 else C("wood", 4)
        elif light > 0.42:
            col = C("cedar", 5) if y <= 7 else C("wood", 6)
        elif light > 0.12:
            col = C("wood", 5)
        elif light > -0.22:
            col = C("wood", 4)
        elif light > -0.55:
            col = C("wood", 3)
        else:
            col = C("wood", 2)

        cv.set(x, y, col)

    # Pruned sawn hazel end-grain at crook tip & small lopped side knot
    cv.set(21, 7, C("cedar", 5))
    cv.set(20, 7, C("cedar", 6))
    cv.set(2, 18, C("wood", 0))
    cv.set(3, 18, C("cedar", 5))
    cv.set(3, 19, C("cedar", 4))

    # Signature horizontal pale hazel bark lenticels along lit trunk and arch
    for (lx, ly) in ((5, 13), (6, 13), (4, 16), (5, 22), (6, 22), (7, 29), (8, 29), (12, 3), (13, 3), (16, 3)):
        if (lx, ly) in branch_pts:
            cv.set(lx, ly, C("cedar", 6) if ly <= 6 else C("cedar", 5))

    # Flared root bark gripping sawn block
    cv.set(6, 35, C("wood", 0))
    cv.set(7, 35, C("wood", 5))
    cv.set(8, 36, C("wood", 4))
    cv.set(9, 36, C("wood", 3))
    cv.set(10, 36, C("wood", 2))
    cv.set(11, 35, C("wood", 1))
    cv.set(12, 35, C("wood", 0))

    return cv.img


def draw_pinecone_scale(cv, cx, y_top, half_w, h, warm_side=0):
    pts = set()
    x_min = int(math.floor(cx - half_w - 1))
    x_max = int(math.ceil(cx + half_w + 1))
    for y in range(int(y_top), int(y_top + h) + 1):
        t = (y - y_top) / float(max(1, h))
        if t < 0.35:
            # Rounded upper shoulder of scale
            u = t / 0.35
            w_cur = half_w * (0.55 + 0.45 * math.sin(u * math.pi * 0.5))
        else:
            # Blunt pinecone bract V-taper toward umbo tip
            u = (t - 0.35) / 0.65
            w_cur = half_w * (1.0 - 0.78 * (u ** 1.25))
        for x in range(x_min, x_max + 1):
            if abs(x - cx) <= w_cur + 0.15:
                pts.add((x, y))

    # Cast 1px dark overlap shadow directly beneath scale tip/lower edge onto iron below
    for (x, y) in pts:
        if (x, y + 1) not in pts and cv.get(x, y + 1)[3] == 255:
            cv.set(x, y + 1, C("kuro", 0))

    # Global left-to-right lighting bias across squat round stove
    stove_bias = (15.5 - cx) / 12.5

    for (x, y) in sorted(pts):
        t = (y - y_top) / float(max(1, h))
        local_nx = (x - cx) / max(1.0, half_w)

        out_left = (x - 1, y) not in pts
        out_right = (x + 1, y) not in pts
        out_top = (x, y - 1) not in pts
        out_bot = (x, y + 1) not in pts

        # Strict material outline on any pixel adjacent to transparent canvas
        touches_empty = any(
            cv.get(x + dx, y + dy)[3] == 0 and (x + dx, y + dy) not in pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if touches_empty or out_bot:
            cv.set(x, y, C("kuro", 0))
            continue

        if out_right:
            col = C("kuro", 1) if stove_bias < 0 else C("kuro", 2)
            if warm_side == 1 and t > 0.35:
                col = C("brick", 2)
            cv.set(x, y, col)
            continue

        if out_left:
            col = C("kuro", 4) if stove_bias > -0.2 else C("kuro", 2)
            if warm_side == -1 and t > 0.35:
                col = C("brick", 3)
            cv.set(x, y, col)
            continue

        if out_top:
            cv.set(x, y, C("kuro", 2) if stove_bias < 0 else C("kuro", 3))
            continue

        # 3/4 upward-facing scale plane (upper 58%) + raised pinecone umbo ridge near tip
        light_val = stove_bias * 0.65 - local_nx * 0.45 + (0.45 if t < 0.58 else -0.15)
        is_umbo = (0.52 <= t <= 0.76) and (abs(x - cx) <= 1.1)

        if is_umbo:
            if stove_bias > 0.15:
                col = C("kuro", 6)
            elif stove_bias > -0.35:
                col = C("kuro", 5)
            else:
                col = C("kuro", 4)
        elif light_val > 0.62:
            col = C("kuro", 6)
        elif light_val > 0.25:
            col = C("kuro", 5)
        elif light_val > -0.10:
            col = C("kuro", 4)
        elif light_val > -0.45:
            col = C("kuro", 3)
        else:
            col = C("kuro", 2)

        # Subtle warm fire bounce on inner scales flanking firebox
        if warm_side == 1 and local_nx > 0.35 and t > 0.45:
            col = C("orange", 1)
        elif warm_side == -1 and local_nx < -0.35 and t > 0.45:
            col = C("brick", 2)

        cv.set(x, y, col)


def build_pinecone_stove():
    cv = PixelCanvas(32, 48)

    # 1. Opaque contact shadow + subtle warm firelight reflection on floor
    cv.ellipse(16.2, 43.6, 12.2, 2.7, C("asphalt", 0))
    cv.ellipse(15.5, 43.2, 10.6, 2.1, C("ink", 0))
    cv.hline(13, 18, 44, C("orange", 0))
    cv.hline(14, 17, 43, C("brick", 1))

    # 2. Back squat feet hints
    for (fx0, fx1, shade) in ((3, 6, 3), (25, 28, 1)):
        cv.rect(fx0, 35, fx1, 39, C("kuro", 0))
        cv.rect(fx0 + 1, 36, fx1 - 1, 38, C("kuro", shade))

    # 3. Solid cast-iron stove core & lower ash bowl (outlined in kuro[0])
    core_pts = set()
    for y in range(9, 41):
        for x in range(3, 29):
            dx = (x - 15.5) / 11.4
            dy = (y - 24.5) / 14.8
            if dx * dx + dy * dy <= 1.0:
                core_pts.add((x, y))
    for (x, y) in core_pts:
        is_outer = any(
            (x + dx, y + dy) not in core_pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            cv.set(x, y, C("kuro", 0))
        else:
            s = 4 if x < 10 else (3 if x < 16 else (2 if x < 22 else 1))
            cv.set(x, y, C("kuro", s))

    # 4. Squat splayed front cast-iron feet (front-left & front-right)
    left_foot = [
        (38, 6, 9),
        (39, 5, 9),
        (40, 5, 9),
        (41, 4, 8),
        (42, 4, 8),
        (43, 4, 8),
        (44, 5, 7),
    ]
    for y, x0, x1 in left_foot:
        for x in range(x0, x1 + 1):
            if y in (38, 44) or x in (x0, x1) or (y == 43 and x in (4, 8)):
                cv.set(x, y, C("kuro", 0))
            elif x <= x0 + 1 and y <= 41:
                cv.set(x, y, C("kuro", 5))
            elif x <= x0 + 2:
                cv.set(x, y, C("kuro", 4))
            else:
                cv.set(x, y, C("kuro", 2))

    right_foot = [
        (38, 22, 25),
        (39, 22, 26),
        (40, 22, 26),
        (41, 23, 27),
        (42, 23, 27),
        (43, 23, 27),
        (44, 24, 26),
    ]
    for y, x0, x1 in right_foot:
        for x in range(x0, x1 + 1):
            if y in (38, 44) or x in (x0, x1) or (y == 43 and x in (23, 27)):
                cv.set(x, y, C("kuro", 0))
            elif x == x0 + 1 and y <= 41:
                cv.set(x, y, C("kuro", 3))
            else:
                cv.set(x, y, C("kuro", 1) if x >= x1 - 1 else C("kuro", 2))

    # 5. THREE TIERS of overlapping pinecone scales (drawn bottom-to-top so upper tiers overlap lower tiers)
    # Tier 3 (Lower tier flanking fire opening, y: 24..36)
    draw_pinecone_scale(cv, 5.5, 24, 3.3, 9)
    draw_pinecone_scale(cv, 25.5, 24, 3.3, 9)
    draw_pinecone_scale(cv, 10.0, 26, 3.9, 10, warm_side=1)
    draw_pinecone_scale(cv, 21.0, 26, 3.9, 10, warm_side=-1)

    # Single orange fire opening near its feet (x: 10..21, y: 30..41)
    cv.hline(13, 18, 30, C("kuro", 0))
    row_31 = [0, 5, 5, 4, 4, 3, 0]  # x: 12..18 -> make symmetric 12..19
    for i, s in enumerate([0, 5, 5, 4, 4, 3, 2, 0]):
        cv.set(12 + i, 31, C("kuro", s))
    cv.set(11, 32, C("kuro", 0))
    cv.set(12, 32, C("kuro", 5))
    for x in range(13, 19):
        cv.set(x, 32, C("orange", 2) if 14 <= x <= 17 else C("orange", 1))
    cv.set(19, 32, C("kuro", 2))
    cv.set(20, 32, C("kuro", 0))

    fire_grid = [
        # x: 13..18, y: 33..38
        [("orange", 1), ("orange", 3), ("orange", 4), ("orange", 2), ("orange", 3), ("orange", 1)],
        [("orange", 2), ("orange", 4), ("orange", 5), ("orange", 3), ("orange", 4), ("orange", 2)],
        [("orange", 3), ("orange", 5), ("yellow", 4), ("orange", 4), ("orange", 5), ("orange", 3)],
        [("orange", 3), ("orange", 5), ("yellow", 5), ("yellow", 4), ("orange", 4), ("orange", 3)],
        [("orange", 2), ("orange", 4), ("yellow", 5), ("yellow", 5), ("orange", 4), ("orange", 2)],
        [("orange", 0), ("orange", 3), ("orange", 5), ("orange", 4), ("orange", 3), ("orange", 0)],
    ]
    for dy, row in enumerate(fire_grid):
        y = 33 + dy
        cv.set(11, y, C("kuro", 0))
        cv.set(12, y, C("brick", 3) if y >= 36 else C("kuro", 4))
        for dx, (r_name, r_idx) in enumerate(row):
            cv.set(13 + dx, y, C(r_name, r_idx))
        cv.set(19, y, C("orange", 1) if y >= 35 else C("brick", 2))
        cv.set(20, y, C("kuro", 0))

    # Protruding 3/4 hearth sill / ash lip at y: 39..41
    sill_39 = [
        ("kuro", 0), ("kuro", 4), ("rooftile", 3), ("orange", 3),
        ("orange", 4), ("orange", 4), ("orange", 3), ("rooftile", 3),
        ("kuro", 3), ("kuro", 2), ("kuro", 1), ("kuro", 0),
    ]
    for i, (rn, ri) in enumerate(sill_39):
        cv.set(10 + i, 39, C(rn, ri))
    sill_40 = [0, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 0]
    for i, s in enumerate(sill_40):
        cv.set(10 + i, 40, C("kuro", s))
    cv.hline(11, 20, 41, C("kuro", 0))

    # Tier 2 (Middle widest belly tier, 5 staggered scales spanning x: 2..29, y: 17..29)
    draw_pinecone_scale(cv, 5.0, 17, 3.0, 8)
    draw_pinecone_scale(cv, 26.0, 17, 3.0, 8)
    draw_pinecone_scale(cv, 10.0, 19, 4.1, 9)
    draw_pinecone_scale(cv, 21.0, 19, 4.1, 9)
    draw_pinecone_scale(cv, 15.5, 20, 4.5, 9)

    # Tier 1 (Upper shoulder tier + back-top 3/4 crown scales, y: 8..21)
    draw_pinecone_scale(cv, 11.5, 8, 3.4, 6)
    draw_pinecone_scale(cv, 19.5, 8, 3.4, 6)
    draw_pinecone_scale(cv, 7.0, 11, 3.4, 8)
    draw_pinecone_scale(cv, 24.0, 11, 3.4, 8)
    draw_pinecone_scale(cv, 12.5, 12, 4.1, 9)
    draw_pinecone_scale(cv, 18.5, 12, 4.1, 9)

    # 6. Cast-iron apex collar & short stovepipe at the tip (y: 2..13, x: 10..21)
    # 3/4 elliptical pipe base collar (y: 9..13)
    collar_rows = {
        10: (11, [0, 5, 6, 5, 4, 4, 3, 2, 2, 0]),
        11: (10, [0, 5, 6, 5, 5, 4, 3, 3, 2, 1, 1, 0]),
        12: (11, [0, 3, 4, 4, 3, 3, 2, 2, 1, 0]),
        13: (12, [0, 0, 0, 0, 0, 0, 0, 0]),
    }
    for y, (xs, shades) in collar_rows.items():
        for i, s in enumerate(shades):
            cv.set(xs + i, y, C("kuro", s))

    # Short cylindrical stovepipe neck (y: 5..10, x: 12..19)
    neck_shades = [0, 5, 6, 4, 3, 2, 1, 0]
    for y in range(5, 11):
        for i, s in enumerate(neck_shades):
            val = 5 if (i == 2 and y >= 9) else s
            cv.set(12 + i, y, C("kuro", val))

    # 3/4 elliptical top stovepipe rim & dark flue interior (y: 2..6, x: 11..20)
    cv.hline(13, 18, 2, C("kuro", 0))
    row_3 = [
        ("kuro", 0), ("kuro", 6), ("kuro", 0), ("ink", 0),
        ("ink", 0), ("kuro", 0), ("kuro", 4), ("kuro", 0),
    ]
    for i, (rn, ri) in enumerate(row_3):
        cv.set(12 + i, 3, C(rn, ri))

    row_4 = [
        ("kuro", 0), ("kuro", 7), ("ink", 0), ("ink", 0), ("brick", 1),
        ("brick", 1), ("kuro", 0), ("kuro", 3), ("kuro", 2), ("kuro", 0),
    ]
    for i, (rn, ri) in enumerate(row_4):
        cv.set(11 + i, 4, C(rn, ri))

    row_5 = [0, 5, 6, 5, 5, 4, 4, 3, 1, 0]
    for i, s in enumerate(row_5):
        cv.set(11 + i, 5, C("kuro", s))

    row_6 = [0, 2, 3, 2, 2, 1, 1, 0]
    for i, s in enumerate(row_6):
        cv.set(12 + i, 6, C("kuro", s))

    return cv.img


def build_walking_staff_bundle():
    cv = PixelCanvas(48, 16)

    # 1. Ground contact shadow under bundle, lower splayed handles, and right tips
    cv.hline(3, 6, 13, C("pavement", 0))
    cv.hline(3, 5, 14, C("ink", 0))
    cv.hline(10, 16, 15, C("ink", 0))
    cv.set(17, 14, C("ink", 0))
    cv.hline(18, 34, 14, C("ink", 0))
    cv.hline(35, 41, 15, C("ink", 0))
    cv.set(42, 14, C("pavement", 0))
    cv.hline(43, 45, 11, C("pavement", 0))

    # 2. Four stout hazel walking-stick shafts (x: 6..46), tightly pinched at middle strap (x: 20..27)
    # Stick 1 (Back-top stick): splays up-left to handle and up-right to ferrule
    for x in range(14, 44):
        if x <= 15:
            y0 = 1
        elif x <= 17:
            y0 = 2
        elif x <= 27:
            y0 = 3
        elif x <= 35:
            y0 = 2
        else:
            y0 = 1

        cv.set(x, y0 - 1, C("wood", 0))
        if x >= 41:
            # Steel walking ferrule
            if x == 43:
                cv.set(x, y0 - 1, (0, 0, 0, 0))
                cv.set(x, y0, C("kuro", 0))
                cv.set(x, y0 + 1, C("kuro", 0))
            else:
                cv.set(x, y0 - 1, C("kuro", 0))
                cv.set(x, y0, C("steel", 5))
                cv.set(x, y0 + 1, C("steel", 3))
                cv.set(x, y0 + 2, C("kuro", 0))
        else:
            top_c = C("cedar", 6) if x in (17, 30, 31, 37) else C("cedar", 5)
            bot_c = C("wood", 5) if x < 20 else C("wood", 4)
            cv.set(x, y0, top_c)
            cv.set(x, y0 + 1, bot_c)
            cv.set(x, y0 + 2, C("wood", 0))

    # Stick 2 (Upper-front hero top-plane stick): longest right shaft, reaches far-left upper hook
    for x in range(5, 47):
        y0 = 5 if x <= 37 else 4
        cv.set(x, y0 - 1, C("wood", 0))
        if x >= 44:
            if x == 46:
                cv.set(x, y0 - 1, (0, 0, 0, 0))
                cv.set(x, y0, C("kuro", 0))
                cv.set(x, y0 + 1, C("kuro", 0))
            else:
                cv.set(x, y0 - 1, C("kuro", 0))
                cv.set(x, y0, C("steel", 6))
                cv.set(x, y0 + 1, C("steel", 4))
                cv.set(x, y0 + 2, C("kuro", 0))
        else:
            if x <= 8:
                top_c = C("cedar", 6)
                bot_c = C("cedar", 5)
            else:
                top_c = C("cedar", 6) if x in (12, 13, 18, 29, 34, 35, 41) else C("wood", 6)
                bot_c = C("wood", 4) if x in (15, 32, 39) else C("wood", 5)
            cv.set(x, y0, top_c)
            cv.set(x, y0 + 1, bot_c)
            cv.set(x, y0 + 2, C("wood", 1) if 18 <= x <= 36 else C("wood", 0))

    # Stick 3 (Front-middle stick): shaded 3/4 front face of bundle
    for x in range(5, 46):
        y0 = 8
        cv.set(x, y0 - 1, C("wood", 0))
        if x >= 43:
            if x == 45:
                cv.set(x, y0 - 1, (0, 0, 0, 0))
                cv.set(x, y0, C("kuro", 0))
                cv.set(x, y0 + 1, C("kuro", 0))
            else:
                cv.set(x, y0 - 1, C("kuro", 0))
                cv.set(x, y0, C("steel", 5))
                cv.set(x, y0 + 1, C("steel", 2))
                cv.set(x, y0 + 2, C("kuro", 0))
        else:
            if x <= 8:
                top_c = C("cedar", 5)
                bot_c = C("cedar", 4)
            else:
                top_c = C("cedar", 5) if x in (11, 16, 31, 37, 38) else C("wood", 5)
                bot_c = C("wood", 2) if x in (14, 34, 40) else C("wood", 3)
            cv.set(x, y0, top_c)
            cv.set(x, y0 + 1, bot_c)
            cv.set(x, y0 + 2, C("wood", 0))

    # Stick 4 (Front-bottom stick): splays down-left to front crook and down-right to lower ferrule
    for x in range(14, 43):
        y0 = 11 if x <= 34 else 12
        cv.set(x, y0 - 1, C("wood", 0))
        if x >= 40:
            if x == 42:
                cv.set(x, y0 - 1, (0, 0, 0, 0))
                cv.set(x, y0, C("kuro", 0))
                cv.set(x, y0 + 1, C("kuro", 0))
            else:
                cv.set(x, y0 - 1, C("kuro", 0))
                cv.set(x, y0, C("steel", 4))
                cv.set(x, y0 + 1, C("steel", 2))
                cv.set(x, y0 + 2, C("kuro", 0))
        else:
            top_c = C("cedar", 4) if x in (17, 30, 36) else C("wood", 4)
            bot_c = C("wood", 2)
            cv.set(x, y0, top_c)
            cv.set(x, y0 + 1, bot_c)
            cv.set(x, y0 + 2, C("wood", 0))

    # 3. Four splayed polished crooked J-handles at the left end (x: 1..16)
    def stamp_pattern(x_off, y_off, rows, legend):
        for dy, line in enumerate(rows):
            for dx, ch in enumerate(line):
                if ch != ".":
                    cv.set(x_off + dx, y_off + dy, legend[ch])

    hook_legend = {
        "#": C("wood", 0),
        "S": C("cream", 5),
        "6": C("cedar", 6),
        "5": C("cedar", 5),
        "4": C("cedar", 4),
        "3": C("cedar", 3),
        "W": C("wood", 5),
        "D": C("wood", 3),
    }

    # Handle 1 (Back-top crooked handle arching up at x: 8..15, y: 0..4)
    stamp_pattern(8, 0, [
        "..#####.",
        ".#6SS65#",
        "#65#454#",
        "#4#..5W.",
        ".#...###",
    ], hook_legend)

    # Handle 2 (Upper-left hero crooked handle curving up-left at x: 1..6, y: 1..7)
    stamp_pattern(1, 1, [
        "..###.",
        ".#6S6#",
        "#65#4#",
        "#65.##",
        "#65566",
        ".#4455",
        "..####",
    ], hook_legend)

    # Handle 3 (Lower-left crooked handle curving down-forward at x: 1..6, y: 7..13)
    stamp_pattern(1, 7, [
        "..####",
        ".#6555",
        "#S6544",
        "#65.##",
        "#54#4#",
        ".#454#",
        "..###.",
    ], hook_legend)

    # Handle 4 (Front-bottom crooked handle splaying down-forward at x: 9..16, y: 10..14)
    stamp_pattern(9, 10, [
        ".######.",
        "#54..44.",
        "#5#.454#",
        "#45543D#",
        ".######.",
    ], hook_legend)

    # 4. Tight russet leather strap binding the middle (x: 20..27, y: 2..13) with brass cinch buckle
    cv.hline(20, 27, 2, C("brick", 0))
    cv.hline(20, 27, 13, C("brick", 0))

    # Left & right leather wrap edges biting into bundle waist
    for y in range(3, 13):
        edge_l = C("brick", 4) if y <= 5 else (C("brick", 2) if y <= 9 else C("brick", 0))
        edge_r = C("brick", 3) if y <= 5 else (C("brick", 1) if y <= 9 else C("brick", 0))
        cv.set(20, y, edge_l if y not in (3, 12) else C("brick", 0))
        cv.set(27, y, edge_r if y not in (3, 12) else C("brick", 0))

    strap_body = [
        # x: 21..26, y: 3..12 (3/4 top plane y:3..7, front face y:8..12, double russet wrap + buckle)
        [("brick", 5), ("brick", 6), ("brick", 4), ("brick", 5), ("brick", 6), ("brick", 5)],
        [("brick", 5), ("brick", 6), ("brick", 3), ("brick", 5), ("brick", 6), ("brick", 4)],
        [("brick", 4), ("brick", 5), ("brick", 2), ("brick", 4), ("brick", 5), ("brick", 4)],
        [("brick", 4), ("yellow", 5), ("yellow", 4), ("yellow", 4), ("brick", 4), ("brick", 3)],
        [("brick", 3), ("yellow", 4), ("brick", 4), ("yellow", 3), ("brick", 3), ("brick", 3)],
        [("brick", 2), ("yellow", 3), ("yellow", 2), ("yellow", 2), ("brick", 2), ("brick", 2)],
        [("brick", 2), ("brick", 3), ("brick", 4), ("brick", 1), ("brick", 2), ("brick", 2)],
        [("brick", 2), ("brick", 2), ("brick", 3), ("brick", 1), ("brick", 2), ("brick", 1)],
        [("brick", 1), ("brick", 2), ("brick", 2), ("brick", 1), ("brick", 1), ("brick", 1)],
        [("brick", 1), ("brick", 1), ("brick", 1), ("brick", 0), ("brick", 1), ("brick", 0)],
    ]
    for dy, row in enumerate(strap_body):
        y = 3 + dy
        for dx, (rn, ri) in enumerate(row):
            cv.set(21 + dx, y, C(rn, ri))

    return cv.img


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
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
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
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-crook-lantern", (32, 48), build_crook_lantern()),
        ("fa-lodge-pinecone-stove", (32, 48), build_pinecone_stove()),
        ("fa-lodge-walking-staff-bundle", (48, 16), build_walking_staff_bundle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()