import math
import os
import pathlib
import random
import sys
from PIL import Image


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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, color)


def is_mask_edge(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def cordate_leaf_local(
    x: int, y: int, cx: float, cy: float, rx: float, ry: float, angle_deg: float
) -> tuple[bool, float, float]:
    rad = math.radians(angle_deg)
    dx = x - cx
    dy = y - cy
    px = dx * math.cos(rad) + dy * math.sin(rad)
    py = -dx * math.sin(rad) + dy * math.cos(rad)
    u = px / rx
    v = py / ry
    t = (v + 1.0) * 0.5
    if t < -0.02 or t > 1.0:
        return (False, u, v)
    t_clamped = max(0.0, t)
    if t_clamped <= 0.58:
        s = t_clamped / 0.58
        w = 0.11 + 0.89 * (s ** 0.78)
    else:
        q = (t_clamped - 0.58) / 0.42
        w = math.sqrt(max(0.0, 1.0 - 0.80 * (q ** 1.85)))
    if abs(u) > w:
        return (False, u, v)
    if abs(u) < 0.40:
        t_limit = 0.73 + 0.27 * ((abs(u) / 0.40) ** 1.35)
        if t_clamped > t_limit:
            return (False, u, v)
    return (True, u, v)


def render_linden_leaf(
    canvas: PixelCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle_deg: float,
    light_bias: int = 0,
) -> set[tuple[int, int]]:
    foliage = PAL["foliage"]
    mask: set[tuple[int, int]] = set()
    coords: dict[tuple[int, int], tuple[float, float]] = {}

    for y in range(canvas.h):
        for x in range(canvas.w):
            inside, u, v = cordate_leaf_local(x, y, cx, cy, rx, ry, angle_deg)
            if inside:
                mask.add((x, y))
                coords[(x, y)] = (u, v)

    for (x, y) in mask:
        if is_mask_edge(mask, x, y):
            canvas.set(x, y, foliage[0])
            continue
        u, v = coords[(x, y)]
        sx = (x - cx) / max(1.0, rx)
        sy = (y - cy) / max(1.0, ry)
        lit = -(0.65 * sx + 0.55 * sy)

        if lit > 0.36:
            idx = 5
        elif lit > 0.02:
            idx = 4
        elif lit > -0.35:
            idx = 3
        else:
            idx = 2

        idx = max(1, min(6, idx + light_bias))

        # Linden central midrib and herringbone lateral veins
        is_midrib = abs(u) <= 0.10 and -0.68 <= v <= 0.46
        is_side_vein = False
        if 0.10 < abs(u) < 0.72:
            for v0 in (-0.30, 0.04, 0.34):
                if abs((v - v0) + 0.52 * abs(u)) < 0.085:
                    is_side_vein = True
                    break

        if is_midrib:
            idx = min(6, max(5, idx + 1))
        elif is_side_vein:
            idx = min(6, idx + 1)

        canvas.set(x, y, foliage[idx])

    return mask


def apply_leaf_overlap_shadow(
    canvas: PixelCanvas,
    under_masks: list[set[tuple[int, int]]],
    over_mask: set[tuple[int, int]],
) -> None:
    foliage = PAL["foliage"]
    combined_under = set().union(*under_masks)
    for (x, y) in combined_under:
        if (x, y) in over_mask or is_mask_edge(combined_under, x, y):
            continue
        near_over = False
        for ox in range(x - 2, x + 2):
            for oy in range(y - 2, y + 2):
                if (ox, oy) in over_mask:
                    near_over = True
                    break
            if near_over:
                break
        if near_over:
            cur = canvas.get(x, y)
            if cur in foliage[2:]:
                new_idx = max(1, foliage.index(cur) - 2)
                canvas.set(x, y, foliage[new_idx])


def build_linden_fan_bed() -> Image.Image:
    c = PixelCanvas(48, 32)
    ink = PAL["ink"]
    cream = PAL["cream"]
    white = PAL["white"]
    kinari = PAL["kinari"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]

    # 1. Soft grounded contact shadow underneath the low tapering bed
    c.hline(8, 16, 30, ink[1])
    c.hline(9, 15, 29, ink[0])
    for x in range(14, 45):
        t = (x - 14) / 30.0
        sy = int(round(28.2 - 3.0 * (t ** 1.15)))
        c.set(x, sy, ink[0])
        if x < 43:
            c.set(x, sy + 1, ink[1])
    c.hline(38, 42, 27, ink[0])
    c.hline(37, 43, 28, ink[1])

    # 2. Back-left birch headboard post support
    for y in range(10, 16):
        for x in range(15, 20):
            if x in (15, 19) or y in (10, 15):
                c.set(x, y, cream[0])
            elif x == 16 or y == 11:
                c.set(x, y, cream[5])
            else:
                c.set(x, y, cream[3])

    # 3. Fan of three overlapping heart-shaped linden leaves (headboard)
    mask_right = render_linden_leaf(c, cx=17.8, cy=7.8, rx=5.3, ry=5.8, angle_deg=34.0, light_bias=-1)
    mask_left = render_linden_leaf(c, cx=7.6, cy=13.7, rx=5.3, ry=5.8, angle_deg=-45.0, light_bias=0)

    # Precompute center main leaf mask to cast overlap shadow on side leaves
    center_preview: set[tuple[int, int]] = set()
    for y in range(c.h):
        for x in range(c.w):
            inside, _, _ = cordate_leaf_local(x, y, 11.6, 7.6, 5.7, 6.2, -6.0)
            if inside:
                center_preview.add((x, y))
    apply_leaf_overlap_shadow(c, [mask_right, mask_left], center_preview)
    render_linden_leaf(c, cx=11.6, cy=7.6, rx=5.7, ry=6.2, angle_deg=-6.0, light_bias=0)

    # Birch petiole/stem ribs tying the 3 leaves into the birch headboard cradle
    for sx, sy in ((11, 13), (12, 14), (10, 17), (10, 18), (15, 12), (16, 12)):
        c.set(sx, sy, cream[4])
        if c.get(sx + 1, sy) == (0, 0, 0, 0):
            c.set(sx + 1, sy, cream[0])

    # 4. Low birch bed frame, tapering from wide head (left) to narrow curved foot (right)
    def y_back(x: int) -> int:
        if x <= 18:
            return 11
        t = (x - 18) / 27.0
        return int(round(11.0 + 4.4 * (t ** 1.25)))

    def y_mattress_front(x: int) -> int:
        if x <= 19:
            return 21
        t = (x - 19) / 25.0
        return int(round(21.0 - 3.2 * (t ** 1.15)))

    def y_rail_bottom(x: int) -> int:
        if x <= 18:
            return 27
        t = (x - 18) / 27.0
        return int(round(27.0 - 4.5 * (t ** 1.12)))

    # Draw main birch bed hull & side rail
    bed_mask: set[tuple[int, int]] = set()
    for x in range(10, 46):
        yb = y_back(x)
        if x < 17:
            yb = max(yb, int(round(11 + (17 - x) * 1.35)))
        yr = y_rail_bottom(x)
        if x == 45:
            yb += 1
            yr -= 1
        for y in range(yb, yr + 1):
            bed_mask.add((x, y))

    # Add sturdy low front-left and front-right birch feet + front headboard post
    for x in range(9, 14):
        for y in range(19, 30):
            if y == 19 and x in (9, 13):
                continue
            if y == 29 and x in (9, 13):
                continue
            bed_mask.add((x, y))

    for x in range(38, 43):
        for y in range(22, 27):
            if y == 26 and x in (38, 42):
                continue
            bed_mask.add((x, y))

    for (x, y) in bed_mask:
        if is_mask_edge(bed_mask, x, y):
            c.set(x, y, cream[0])
        else:
            yb = y_back(x)
            yr = y_rail_bottom(x)
            if x >= 41 and y <= yb + 2:
                c.set(x, y, cream[6] if y == yb + 1 else cream[5])
            elif x <= 12 and y <= 21:
                c.set(x, y, cream[6] if x == 10 else cream[5])
            elif y >= yr - 1 or (x in (12, 41) and y >= 24):
                c.set(x, y, cream[2])
            elif y <= y_mattress_front(x) + 1:
                c.set(x, y, cream[5])
            else:
                c.set(x, y, cream[4] if x < 34 else cream[3])

    # Carved front-left birch post outline separation & birch bark lenticel marks
    c.vline(13, 21, 27, cream[1])
    c.hline(10, 12, 20, cream[6])
    for lx, ly in ((16, 25), (22, 25), (28, 24), (34, 23), (42, 20)):
        c.set(lx, ly, cream[1])
        c.set(lx + 1, ly, cream[2])

    # 5. Plump white linen pillow angled with the 3/4 headboard + folded cream sheet cuff
    pillow_mask: set[tuple[int, int]] = set()
    for y in range(12, 21):
        xl = int(round(16.2 - (y - 12) * 0.52))
        xr = xl + 5
        for x in range(xl, xr + 1):
            if (y == 12 and x in (xl, xr)) or (y == 20 and x in (xl, xr)):
                continue
            pillow_mask.add((x, y))

    for (x, y) in pillow_mask:
        if is_mask_edge(pillow_mask, x, y):
            c.set(x, y, white[0])
        else:
            xl = int(round(16.2 - (y - 12) * 0.52))
            if y <= 15 and x <= xl + 3:
                c.set(x, y, white[6])
            elif y <= 17 and x <= xl + 4:
                c.set(x, y, white[5])
            elif y == 19 or x >= xl + 4:
                c.set(x, y, white[3])
            else:
                c.set(x, y, white[4])

    # Folded sheet cuff separating pillow and moss-green quilt
    for y in range(11, 23):
        xc = int(round(21.2 - (y - 11) * 0.45))
        for dx in range(3):
            px = xc + dx
            if y == 11 or y == 22:
                c.set(px, y, kinari[0])
            elif dx == 0:
                c.set(px, y, kinari[1])
            elif y >= 20:
                c.set(px, y, kinari[3])
            else:
                c.set(px, y, kinari[5] if y <= 16 else kinari[4])

    # 6. Moss-green quilt tapering toward the foot (top plane + draped front skirt)
    quilt_mask: set[tuple[int, int]] = set()
    for x in range(18, 43):
        qt = y_back(x)
        qf = y_mattress_front(x)
        if x <= 39:
            t_drape = max(0.0, (x - 18) / 21.0)
            overhang = int(round(3.0 - 1.6 * t_drape))
        else:
            overhang = 0
        qb = qf + overhang
        for y in range(qt, qb + 1):
            xc_sheet = int(round(23.3 - (y - 11) * 0.45))
            if x < xc_sheet:
                continue
            if x == 42 and (y <= qt or y >= qb):
                continue
            quilt_mask.add((x, y))

    # Cast 1px shadow from quilt hem onto the pale birch side rail beneath
    for (x, y) in quilt_mask:
        if (x, y + 1) not in quilt_mask and (x, y + 1) in bed_mask and not is_mask_edge(bed_mask, x, y + 1):
            c.set(x, y + 1, cream[1])

    for (x, y) in quilt_mask:
        if is_mask_edge(quilt_mask, x, y):
            c.set(x, y, moss[0])
            continue
        qt = y_back(x)
        qf = y_mattress_front(x)
        if y < qf:
            # Visible 3/4 top plane of the tapering moss quilt
            rel_y = (y - qt) / max(1.0, float(qf - qt))
            if rel_y < 0.35 and x < 36:
                col = moss[5]
            elif rel_y < 0.72:
                col = moss[4]
            else:
                col = moss[3]

            # Quilted leaf-chevron stitching texture
            mid_y = (qt + qf) * 0.5
            chevron = (x + int(round(abs(y - mid_y) * 1.2))) % 6
            if chevron == 0:
                col = moss[3] if col != moss[3] else moss[2]
            elif chevron == 1 and rel_y < 0.75:
                col = moss[5]
            c.set(x, y, col)
        elif y == qf:
            # Rounded sunlit front fold between top plane and hanging skirt
            c.set(x, y, moss[5] if (x % 5 != 0 and x < 37) else moss[4])
        else:
            # Front draped overhang showing vertical fabric folds
            pleat = x % 5
            if pleat == 0:
                c.set(x, y, moss[1])
            elif pleat == 2 and y == qf + 1:
                c.set(x, y, moss[3])
            else:
                c.set(x, y, moss[2])

    # Crisp dark leaf-stem accent on the front headboard corner where front leaf meets birch post
    c.set(9, 19, foliage[0])
    return c.img


def dist_to_segment(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> tuple[float, float]:
    vx, vy = x2 - x1, y2 - y1
    wx, wy = px - x1, py - y1
    l2 = vx * vx + vy * vy
    if l2 == 0.0:
        return (math.hypot(px - x1, py - y1), 0.0)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = x1 + t * vx
    proj_y = y1 + t * vy
    return (math.hypot(px - proj_x, py - proj_y), t)


def build_silver_otter_statue() -> Image.Image:
    c = PixelCanvas(32, 32)
    ink = PAL["ink"]
    midori = PAL["midori"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    cream = PAL["cream"]

    # 1. Grounded contact shadow beneath plinth
    c.hline(6, 25, 30, ink[0])
    c.set(5, 30, ink[1])
    c.set(26, 30, ink[1])
    c.set(4, 29, ink[1])
    c.set(27, 29, ink[1])

    # 2. Low green marble plinth in strict 3/4 top-down view (top plane y=19..23, front face y=24..29)
    plinth_mask: set[tuple[int, int]] = set()
    row_spans = {
        19: (7, 24),
        20: (6, 25),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (5, 26),
        26: (5, 26),
        27: (5, 26),
        28: (4, 27),
        29: (5, 26),
    }
    for y, (x1, x2) in row_spans.items():
        for x in range(x1, x2 + 1):
            plinth_mask.add((x, y))

    for (x, y) in plinth_mask:
        if is_mask_edge(plinth_mask, x, y):
            c.set(x, y, midori[0])
            continue
        if y <= 22:
            # Visible top plane of the green marble plinth
            if x <= 12:
                col = midori[6]
            elif x <= 20:
                col = midori[5]
            else:
                col = midori[4]
            # Serpentine green marble veining on top plane
            if (x + y * 2) % 9 == 0:
                col = midori[7]
            elif (x - y * 2) % 7 == 0:
                col = midori[3]
            c.set(x, y, col)
        elif y == 23:
            # Front bevel rim between top plane and front elevation
            if x <= 8:
                c.set(x, y, midori[7])
            elif x <= 21:
                c.set(x, y, midori[6])
            else:
                c.set(x, y, midori[4])
        elif y <= 27:
            # Chamfered front and side vertical faces
            if x <= 7:
                col = midori[5] if y <= 25 else midori[4]
            elif x <= 21:
                col = midori[4] if y == 24 else midori[3]
                if (x + y) % 8 == 0:
                    col = midori[6]
                elif (x + y) % 8 == 1:
                    col = midori[5]
                elif (x - y) % 6 == 0:
                    col = midori[2]
            else:
                col = midori[2] if x == 22 else midori[1]
            c.set(x, y, col)
        elif y == 28:
            # Molded base plinth step
            if x <= 9:
                c.set(x, y, midori[6])
            elif x <= 20:
                c.set(x, y, midori[4])
            else:
                c.set(x, y, midori[2])

    # Ambient contact shadow of seated otter on the plinth top plane
    for y in (21, 22):
        for x in range(8, 24):
            if (x, y) in plinth_mask and not is_mask_edge(plinth_mask, x, y):
                c.set(x, y, midori[2] if x <= 14 else midori[1])

    # 3. Seated silver otter statue (head, low side ears, sleek pear torso, haunches & hind feet)
    otter_mask: set[tuple[int, int]] = set()
    body_spans = {
        2: (13, 18),
        3: (11, 20),
        4: (9, 22),   # Low-set rounded otter ears at x=9..10 and x=21..22
        5: (9, 22),
        6: (11, 20),
        7: (11, 20),
        8: (12, 19),  # Neck
        9: (11, 20),
        10: (10, 21),
        11: (9, 22),
        12: (9, 22),
        13: (9, 22),
        14: (10, 21),
        15: (10, 21),
        16: (9, 22),
        17: (9, 22),
        18: (8, 23),  # Broad seated haunches
        19: (8, 23),
        20: (8, 23),
        21: (8, 23),
    }
    for y, (x1, x2) in body_spans.items():
        for x in range(x1, x2 + 1):
            otter_mask.add((x, y))

    # Webbed hind feet resting forward on the plinth top plane
    for x in range(8, 13):
        otter_mask.add((x, 22))
    for x in range(19, 24):
        otter_mask.add((x, 22))

    for (x, y) in otter_mask:
        if is_mask_edge(otter_mask, x, y):
            c.set(x, y, steel[0])
            continue
        # Metallic cylindrical top-left lighting across silver form
        nx = (x - 15.5) / 7.0
        ny = (y - 11.0) / 10.0
        lit = -(0.72 * nx + 0.35 * ny)
        if lit > 0.48:
            col = coolwhite[5]
        elif lit > 0.22:
            col = steel[6]
        elif lit > -0.05:
            col = steel[5]
        elif lit > -0.32:
            col = steel[4]
        elif lit > -0.58:
            col = steel[3]
        else:
            col = steel[2]
        c.set(x, y, col)

    # Distinct otter facial sculpture: ear hollows, wide-set eyes, diamond nose, plump whisker pads
    c.set(10, 4, steel[0])
    c.set(10, 5, steel[5])
    c.set(21, 4, steel[0])
    c.set(21, 5, steel[2])

    # Eyes & specular brow glints
    c.set(13, 5, steel[0])
    c.set(12, 5, coolwhite[5])
    c.set(18, 5, steel[0])
    c.set(17, 5, steel[6])

    # Sculpted nose & plump twin peanut whisker pads
    c.set(15, 5, coolwhite[5])
    c.set(15, 6, steel[0])
    c.set(16, 6, steel[1])
    for wx in (12, 13, 14):
        c.set(wx, 6, coolwhite[5] if wx <= 13 else steel[6])
        c.set(wx, 7, steel[6] if wx == 12 else steel[5])
    for wx in (17, 18, 19):
        c.set(wx, 6, steel[5] if wx <= 18 else steel[4])
        c.set(wx, 7, steel[4] if wx <= 18 else steel[3])
    c.set(15, 7, steel[2])
    c.set(16, 7, steel[2])
    c.hline(13, 18, 8, steel[2])  # Under-chin shadow

    # Webbed hind foot separation & toe highlights
    for hx in (9, 11):
        c.set(hx, 21, coolwhite[5])
    c.set(10, 21, steel[3])
    c.set(12, 21, steel[0])
    c.set(19, 21, steel[0])
    c.set(20, 21, steel[5])
    c.set(21, 21, steel[2])
    c.set(22, 21, steel[4])
    c.hline(13, 18, 21, steel[0])

    # 4. Smooth warm river stone clutched against chest + sculpted silver paws gripping it
    c.hline(13, 18, 15, steel[1])
    c.hline(14, 17, 16, steel[3])

    stone_mask: set[tuple[int, int]] = set()
    for y in range(10, 15):
        x1, x2 = (14, 17) if y in (10, 14) else (13, 18)
        for x in range(x1, x2 + 1):
            stone_mask.add((x, y))

    for (x, y) in stone_mask:
        if is_mask_edge(stone_mask, x, y):
            c.set(x, y, cream[0])
        elif y == 11 and x in (14, 15):
            c.set(x, y, cream[6])
        elif x + y <= 27:
            c.set(x, y, cream[5] if y == 11 else cream[4])
        elif x == 17 or y == 13:
            c.set(x, y, cream[2])
        else:
            c.set(x, y, cream[3])

    # Left silver forearm & paw cradling left side of stone
    c.set(10, 11, coolwhite[5])
    c.set(11, 11, coolwhite[5])
    c.set(12, 11, steel[6])
    c.set(10, 12, steel[6])
    c.set(11, 12, steel[6])
    c.set(12, 12, coolwhite[5])
    c.set(13, 12, steel[5])
    c.set(10, 13, steel[4])
    c.set(11, 13, steel[4])
    c.set(12, 13, steel[5])
    c.set(13, 13, steel[3])
    c.hline(10, 12, 14, steel[0])

    # Right silver forearm & paw cradling right side of stone
    c.set(20, 11, steel[5])
    c.set(21, 11, steel[4])
    c.set(18, 12, steel[5])
    c.set(19, 12, steel[5])
    c.set(20, 12, steel[4])
    c.set(21, 12, steel[3])
    c.set(18, 13, steel[3])
    c.set(19, 13, steel[3])
    c.set(20, 13, steel[2])
    c.set(21, 13, steel[2])
    c.hline(19, 21, 14, steel[0])

    # 5. Broad silver otter tail curling around right haunch and down the front of the green plinth
    tail_pts = [
        (22.6, 19.2),
        (23.2, 21.3),
        (21.0, 23.3),
        (17.2, 24.8),
        (13.2, 25.6),
        (9.8, 25.3),
    ]
    tail_radii = [2.2, 2.2, 2.1, 1.95, 1.65, 1.05]

    tail_mask: set[tuple[int, int]] = set()
    tail_t_map: dict[tuple[int, int], float] = {}
    num_segs = len(tail_pts) - 1

    for y in range(17, 29):
        for x in range(8, 27):
            best_margin = -999.0
            best_prog = 0.0
            for i in range(num_segs):
                x1, y1 = tail_pts[i]
                x2, y2 = tail_pts[i + 1]
                d, seg_t = dist_to_segment(float(x), float(y), x1, y1, x2, y2)
                r = tail_radii[i] * (1.0 - seg_t) + tail_radii[i + 1] * seg_t
                margin = r - d
                if margin > best_margin:
                    best_margin = margin
                    best_prog = (i + seg_t) / num_segs
            if best_margin >= 0.0:
                tail_mask.add((x, y))
                tail_t_map[(x, y)] = best_prog

    # Cast 1px drop shadow from the curling tail onto the front face of the green marble plinth
    for (x, y) in tail_mask:
        if (x, y + 1) not in tail_mask and (x, y + 1) in plinth_mask and not is_mask_edge(plinth_mask, x, y + 1):
            c.set(x, y + 1, midori[0] if y + 1 >= 26 else midori[1])

    for (x, y) in tail_mask:
        # Seamlessly join upper-right base of tail into the otter's right haunch
        if (x, y) in otter_mask and x <= 22 and y <= 20 and not is_mask_edge(tail_mask, x, y):
            continue
        if is_mask_edge(tail_mask, x, y):
            if (x, y) in otter_mask and x in (21, 22) and y in (18, 19, 20):
                c.set(x, y, steel[4])
            else:
                c.set(x, y, steel[0])
            continue

        # Highlight along the upper-left curve of the broad tail, shaded underside
        has_top_edge = (x, y - 1) not in tail_mask or is_mask_edge(tail_mask, x, y - 1)
        has_bot_edge = (x, y + 1) not in tail_mask or is_mask_edge(tail_mask, x, y + 1)
        prog = tail_t_map[(x, y)]
        if has_top_edge:
            c.set(x, y, coolwhite[5] if 0.25 <= prog <= 0.85 else steel[6])
        elif has_bot_edge:
            c.set(x, y, steel[2] if x >= 15 else steel[3])
        else:
            c.set(x, y, steel[5] if prog >= 0.35 else steel[4])

    return c.img


def build_iris_floor_vase() -> Image.Image:
    c = PixelCanvas(32, 48)
    ink = PAL["ink"]
    cream = PAL["cream"]
    white = PAL["white"]
    blue = PAL["blue"]
    coolwhite = PAL["coolwhite"]

    # 1. Soft elliptical contact shadow under vase foot
    c.hline(9, 22, 46, ink[0])
    c.set(8, 46, ink[1])
    c.set(23, 46, ink[1])
    c.hline(8, 23, 45, ink[1])

    # 2. Back-center tall blue-glazed iris petal rising behind the vase mouth (y=1..17)
    back_petal_spans = {
        1: (15, 16),
        2: (14, 17),
        3: (12, 19),
        4: (11, 20),
        5: (10, 21),
        6: (10, 21),
        7: (10, 21),
        8: (10, 21),
        9: (10, 21),
        10: (10, 21),
        11: (11, 20),
        12: (11, 20),
        13: (11, 20),
        14: (12, 19),
        15: (12, 19),
        16: (12, 19),
    }
    back_mask: set[tuple[int, int]] = set()
    for y, (x1, x2) in back_petal_spans.items():
        for x in range(x1, x2 + 1):
            back_mask.add((x, y))

    for (x, y) in back_mask:
        if is_mask_edge(back_mask, x, y):
            c.set(x, y, blue[0])
            continue
        if x in (12, 13) and 4 <= y <= 9:
            c.set(x, y, coolwhite[5] if x == 12 and y <= 7 else blue[5])
        elif x in (15, 16) and 3 <= y <= 13:
            # Central sculpted iris standard midrib
            c.set(x, y, blue[5] if x == 15 else blue[4])
        elif x <= 14:
            c.set(x, y, blue[4] if y <= 11 else blue[3])
        elif x <= 18:
            c.set(x, y, blue[3] if y <= 10 else blue[2])
        else:
            c.set(x, y, blue[2] if y <= 8 else blue[1])

    # 3. 3/4 top-down open mouth interior of the floor vase (y=14..19, x=9..22)
    mouth_spans = {
        14: (11, 20),
        15: (10, 21),
        16: (9, 22),
        17: (9, 22),
        18: (10, 21),
        19: (11, 20),
    }
    for y, (x1, x2) in mouth_spans.items():
        for x in range(x1, x2 + 1):
            if y == 14:
                c.set(x, y, blue[0])
            elif y == 15:
                c.set(x, y, blue[2] if x >= 16 else blue[1])
            elif y in (16, 17):
                # Deep hollow glazed throat (shaded left, slight top-left light hitting inner right wall)
                if x in (x1, x2):
                    c.set(x, y, blue[0])
                elif x >= 17:
                    c.set(x, y, blue[2] if y == 16 else blue[1])
                else:
                    c.set(x, y, blue[0] if y == 17 else blue[1])
            else:
                c.set(x, y, blue[0])

    # 4. Left & right tall blue-glazed iris petals opening around the mouth (y=3..19)
    left_petal_spans = {
        3: (5, 6),
        4: (4, 8),
        5: (3, 9),
        6: (3, 10),
        7: (3, 11),
        8: (3, 11),
        9: (3, 11),
        10: (4, 11),
        11: (4, 11),
        12: (5, 11),
        13: (5, 12),
        14: (6, 12),
        15: (7, 12),
        16: (8, 12),
        17: (8, 12),
        18: (9, 12),
        19: (9, 12),
    }
    left_mask: set[tuple[int, int]] = set()
    right_mask: set[tuple[int, int]] = set()
    for y, (x1, x2) in left_petal_spans.items():
        for x in range(x1, x2 + 1):
            left_mask.add((x, y))
            right_mask.add((31 - x, y))

    # Subtle overlap shadow on back petal next to side petals
    for (x, y) in back_mask:
        if not is_mask_edge(back_mask, x, y):
            if (x - 1, y) in left_mask or (x + 1, y) in right_mask:
                c.set(x, y, blue[1])

    for (x, y) in left_mask:
        if is_mask_edge(left_mask, x, y):
            c.set(x, y, blue[0])
            continue
        if x <= 5 and 5 <= y <= 9:
            c.set(x, y, coolwhite[5] if x == 4 and y <= 7 else blue[5])
        elif x <= 7 and y <= 13:
            c.set(x, y, blue[5] if y <= 8 else blue[4])
        elif x <= 9:
            c.set(x, y, blue[4] if y <= 10 else blue[3])
        else:
            c.set(x, y, blue[2] if y >= 13 else blue[3])

    for (x, y) in right_mask:
        if is_mask_edge(right_mask, x, y):
            c.set(x, y, blue[0])
            continue
        # Right petal catches top-left light on its inner cupped left half, shaded outer-right edge
        if x in (21, 22) and 6 <= y <= 11:
            c.set(x, y, coolwhite[5] if x == 21 and y <= 8 else blue[5])
        elif x <= 24 and y <= 13:
            c.set(x, y, blue[4] if y <= 10 else blue[3])
        elif x <= 26:
            c.set(x, y, blue[3] if y <= 8 else blue[2])
        else:
            c.set(x, y, blue[1])

    # 5. Tall sculpted cream floor vase body (swelling 3/4 upper shoulders, fluted belly, flared foot)
    vase_half_widths = {
        19: 5,
        20: 5,
        21: 6,
        22: 7,
        23: 9,
        24: 10,
        25: 10,
        26: 10,
        27: 10,
        28: 10,
        29: 10,
        30: 9,
        31: 9,
        32: 8,
        33: 8,
        34: 7,
        35: 7,
        36: 6,
        37: 6,
        38: 5,
        39: 5,
        40: 5,   # Slender molded ankle
        41: 6,   # Flared ceramic foot
        42: 7,
        43: 8,
        44: 7,
        45: 5,   # Curved 3/4 elliptical base front
    }
    vase_mask: set[tuple[int, int]] = set()
    for y, hw in vase_half_widths.items():
        x1 = 16 - hw
        x2 = 15 + hw
        for x in range(x1, x2 + 1):
            vase_mask.add((x, y))

    for (x, y) in vase_mask:
        if is_mask_edge(vase_mask, x, y):
            c.set(x, y, cream[0])
            continue
        hw = vase_half_widths[y]
        x1 = 16 - hw
        u = (x - 15.5) / max(1.0, float(hw))  # -1.0 (left) to +1.0 (right)

        if y in (41, 42):
            # Top bevel of flared foot ring
            if u < -0.25:
                col = cream[6]
            elif u < 0.35:
                col = cream[5]
            else:
                col = cream[3]
        elif y == 40:
            # Molded ankle ring indentation
            col = cream[3] if u < 0.0 else cream[1]
        else:
            # 3/4 top-left lit rounded ceramic cylinder + sunlit upper shoulder
            shoulder_boost = 0.22 if 22 <= y <= 27 else 0.0
            lit = -u + shoulder_boost
            if lit > 0.78 and 23 <= y <= 28:
                col = white[6]
            elif lit > 0.48:
                col = cream[6]
            elif lit > 0.12:
                col = cream[5]
            elif lit > -0.25:
                col = cream[4]
            elif lit > -0.60:
                col = cream[3]
            elif u > 0.80:
                col = cream[2]  # Subtle reflected bounce light along far right curve
            else:
                col = cream[1]

            # Subtle vertical elven ceramic fluting lines on lower belly
            if 29 <= y <= 39:
                if x == x1 + max(2, hw // 2):
                    col = cream[5] if col in (cream[4], cream[5]) else cream[4]
                elif x == 15 + max(2, hw // 2):
                    col = cream[2] if col != cream[1] else cream[1]

        c.set(x, y, col)

    # 6. One broad blue-glazed iris petal folding forward over the mouth rim and down the near side
    front_petal_spans = {
        18: (11, 20),
        19: (10, 21),
        20: (10, 21),
        21: (9, 22),
        22: (9, 22),
        23: (9, 22),
        24: (9, 22),
        25: (9, 22),
        26: (9, 22),
        27: (9, 22),
        28: (9, 22),
        29: (10, 21),
        30: (10, 21),
        31: (11, 20),
        32: (11, 20),
        33: (12, 19),
        34: (13, 18),
        35: (14, 17),
    }
    front_mask: set[tuple[int, int]] = set()
    for y, (x1, x2) in front_petal_spans.items():
        for x in range(x1, x2 + 1):
            front_mask.add((x, y))

    # Cast 1px drop shadow from the overhanging broad petal onto the cream floor vase body
    for (x, y) in front_mask:
        for sx, sy in ((x + 1, y + 1), (x, y + 1)):
            if (sx, sy) not in front_mask and (sx, sy) in vase_mask and not is_mask_edge(vase_mask, sx, sy):
                c.set(sx, sy, cream[1])

    for (x, y) in front_mask:
        if is_mask_edge(front_mask, x, y):
            c.set(x, y, blue[0])
            continue

        if y in (19, 20):
            # Sunlit 3/4 top plane of the petal arching forward over the vase lip
            if 11 <= x <= 17 and y == 19:
                c.set(x, y, coolwhite[5])
            elif x <= 18:
                c.set(x, y, blue[5])
            else:
                c.set(x, y, blue[4])
        elif y == 21:
            # High-gloss ceramic roll at the fold bend
            if 12 <= x <= 16:
                c.set(x, y, coolwhite[5])
            elif x <= 19:
                c.set(x, y, blue[5])
            else:
                c.set(x, y, blue[3])
        else:
            # Broad iris fall blade draping down the near side of the vase
            if x in (15, 16) and y <= 32:
                # Sculpted central petal rib
                if y <= 25 and x == 15:
                    c.set(x, y, coolwhite[4])
                else:
                    c.set(x, y, blue[5] if x == 15 else blue[4])
            elif x < 15:
                # Sunlit left wing of the folded iris petal with delicate diagonal glaze veins
                vein = (x + y) % 5 == 0 and y <= 30
                if x <= 11 and y <= 27:
                    c.set(x, y, coolwhite[4] if (x == 10 and y in (23, 24)) else blue[5])
                elif y <= 29:
                    c.set(x, y, blue[5] if vein else blue[4])
                else:
                    c.set(x, y, blue[4] if vein else blue[3])
            else:
                # Shaded cobalt right wing of the folded iris petal
                vein = (y - x) % 5 == 0 and y <= 29
                if x <= 18 and y <= 28:
                    c.set(x, y, blue[4] if vein else blue[3])
                elif x <= 20 and y <= 31:
                    c.set(x, y, blue[2])
                else:
                    c.set(x, y, blue[1])

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely empty")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    specs = [
        ("fa-elven-linden-fan-bed", (48, 32), build_linden_fan_bed),
        ("fa-elven-silver-otter-statue", (32, 32), build_silver_otter_statue),
        ("fa-elven-iris-floor-vase", (32, 48), build_iris_floor_vase),
    ]

    for sprite_id, size, builder in specs:
        sprite = builder()
        validate_sprite(sprite, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()