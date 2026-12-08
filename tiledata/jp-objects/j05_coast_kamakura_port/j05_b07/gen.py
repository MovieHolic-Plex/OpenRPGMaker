#!/usr/bin/env python3
"""
J05_B07 — Japanese Coastal & Kamakura Port Objects (10-Pack)
Pure 1-Pass object-gen-v2 generator locked 100% to fable-city.json.

Sprites:
 1. jp-j05-sea-rocks-barnacle (48x32, 3x2, C)
 2. jp-j05-sea-rock-arch      (48x32, 3x2, C)
 3. jp-j05-driftwood-log-lg   (48x16, 3x1, C)
 4. jp-j05-pine-windswept     (48x64, 3x4, C, --urban-class tree-boulevard)
 5. jp-j05-hydrangea-kamakura (48x32, 3x2, C)
 6. jp-j05-beach-grass-dune   (48x16, 3x1, C)
 7. jp-j05-tidepool-starfish  (32x32, 2x2, C)
 8. jp-j05-seagull-pilings    (48x32, 3x2, C)
 9. jp-j05-salt-bush-fence    (64x16, 4x1, C)
10. jp-j05-coastal-jizo-sea   (32x32, 2x2, C)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _hex_to_rgba(hx: str) -> RGBA:
    s = hx.strip().lstrip("#")
    rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    assert rgb != (0, 0, 0), "Pure black #000000 is forbidden"
    return (rgb[0], rgb[1], rgb[2], 255)


def _load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [_hex_to_rgba(c) for c in v] for k, v in raw["ramps"].items()}


R = _load_ramps()
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in R.values() for c in ramp}


def _h(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash for subtle organic pixel clustering."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFF


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA, thick: int = 1) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            if thick <= 1:
                self.set(x, y, c)
            else:
                r = thick // 2
                for dy in range(-r, thick - r):
                    for dx in range(-r, thick - r):
                        if abs(dx) + abs(dy) <= thick:
                            self.set(x + dx, y + dy, c)

    def poly_fill(self, pts: list[tuple[float, float]], c: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.25
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k]))
                xb = int(math.floor(xs[k + 1]))
                for x in range(xa, xb + 1):
                    self.set(x, y, c)

    def outline_nonzero(self, c: RGBA, only_bottom_right: bool = False) -> None:
        to_set: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.get(x, y)[3] != 0:
                    continue
                dirs = [(-1, 0), (0, -1)] if only_bottom_right else [(-1, 0), (1, 0), (0, -1), (0, 1)]
                for dx, dy in dirs:
                    if self.get(x + dx, y + dy)[3] == 255:
                        to_set.append((x, y))
                        break
        for x, y in to_set:
            self.set(x, y, c)


def _draw_rock_mass(
    cv: Canvas,
    top_pts: list[tuple[float, float]],
    base_pts: list[tuple[float, float]],
    ramp: list[RGBA],
    seed: int = 1,
    wet_y: int = 999,
) -> None:
    """Sculpt a faceted 3/4 coastal boulder with distinct top table, sunlit facets, and dark vertical crevices."""
    full_poly = top_pts[: len(top_pts) // 2 + 1] + base_pts
    # Fill entire vertical rock body first
    cv.poly_fill(base_pts, ramp[2])
    cv.poly_fill(top_pts, ramp[4])

    # Bounding box for facet shading
    all_x = [p[0] for p in top_pts + base_pts]
    all_y = [p[1] for p in top_pts + base_pts]
    x0, x1 = max(0, int(min(all_x)) - 1), min(cv.w - 1, int(max(all_x)) + 1)
    y0, y1 = max(0, int(min(all_y)) - 1), min(cv.h - 1, int(max(all_y)) + 1)

    # Mark top plane mask
    top_cv = Canvas(cv.w, cv.h)
    top_cv.poly_fill(top_pts, ramp[4])
    cx = sum(p[0] for p in top_pts) / len(top_pts)
    cy = sum(p[1] for p in top_pts) / len(top_pts)

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            cur = cv.get(x, y)
            if cur[3] == 0:
                continue
            in_top = top_cv.get(x, y)[3] == 255
            # Check edge contour
            is_edge = any(cv.get(x + dx, y + dy)[3] == 0 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge:
                if y <= cy and x <= cx + 3:
                    cv.set(x, y, ramp[1])
                else:
                    cv.set(x, y, ramp[0])
                continue

            n = _h(x // 2, y // 2, seed) % 7
            if in_top:
                # 3/4 sunlit top table
                bias = (cx - x) * 0.14 + (cy - y) * 0.22
                idx = 5 if bias > 0.6 else (4 if bias > -0.7 else 3)
                if n == 0 and idx < len(ramp) - 2:
                    idx += 1
                elif n == 1:
                    idx = max(2, idx - 1)
                # Crisp front lip highlight along south rim of top plane
                if top_cv.get(x, y + 1)[3] == 0 and x <= cx + 4:
                    idx = min(len(ramp) - 2, 5)
                cv.set(x, y, ramp[idx])
            else:
                # Front/side vertical cliff face
                idx = 3 if x < cx - 2 else (2 if x < cx + 4 else 1)
                # Under-lip 1px shadow right below top plane
                if top_cv.get(x, y - 1)[3] == 255:
                    idx = 1
                # Wet dark tidal zone near water
                if y >= wet_y:
                    idx = max(0, idx - 1)
                # Vertical basalt crack lines
                if ((x + seed) % 6 == 0 and (y + x // 3) % 4 != 0) or n == 0:
                    idx = max(0, idx - 1)
                cv.set(x, y, ramp[idx])


# ---------------------------------------------------------------------------
# 1. jp-j05-sea-rocks-barnacle (48x32, 3x2, C)
# ---------------------------------------------------------------------------
def gen_sea_rocks_barnacle() -> Canvas:
    cv = Canvas(48, 32)
    kuro = R["kuro"]
    glass = R["glass"]
    teal = R["teal"]
    white = R["white"]
    coolw = R["coolwhite"]
    cream = R["cream"]
    stone = R["stone"]
    fol = R["foliage"]
    grn = R["green"]

    # Shallow tidal water & surf skirt at base (y=20..30)
    cv.ellipse(23, 25, 21, 5.5, glass[2])
    cv.ellipse(15, 24, 12, 4.8, glass[1])
    cv.ellipse(33, 25, 12, 4.5, teal[1])
    # Tidal pool pocket in center
    cv.ellipse(24, 24, 9, 3.6, teal[2])
    cv.hline(20, 27, 25, teal[3])

    # Crisp white surf foam wreath around rocks
    surf_pts = [
        (3, 24), (4, 26), (6, 27), (8, 28), (11, 29), (14, 29), (18, 30),
        (22, 30), (26, 29), (30, 30), (34, 29), (38, 28), (41, 27), (43, 25),
        (44, 23), (42, 22), (5, 22),
    ]
    for sx, sy in surf_pts:
        cv.set(sx, sy, white[6])
        cv.set(sx + 1, sy, coolw[4])
        if sy < 30:
            cv.set(sx, sy + 1, glass[4])
    # Extra inner surf lace bubbles
    for x in range(6, 42):
        h = _h(x, 27, 11)
        if h % 3 == 0:
            y_f = 27 + (1 if 12 < x < 35 else 0) + (h % 2)
            if y_f < 31:
                cv.set(x, y_f, white[5] if h % 2 == 0 else coolw[5])
        if 15 <= x <= 32 and h % 4 == 1:
            cv.set(x, 26, glass[5])

    # Back-right secondary volcanic boulder
    _draw_rock_mass(
        cv,
        top_pts=[(25, 8), (33, 6), (40, 9), (41, 13), (34, 15), (26, 13)],
        base_pts=[(24, 11), (41, 11), (43, 22), (38, 25), (28, 25), (23, 21)],
        ramp=kuro,
        seed=21,
        wet_y=19,
    )

    # Main left rugged volcanic crag (tallest 3/4 table boulder)
    _draw_rock_mass(
        cv,
        top_pts=[(7, 6), (15, 3), (23, 5), (25, 10), (19, 13), (10, 12), (6, 9)],
        base_pts=[(6, 9), (25, 10), (26, 22), (20, 26), (10, 26), (5, 22), (4, 15)],
        ramp=kuro,
        seed=7,
        wet_y=18,
    )

    # Foreground low flat tidal ledge boulder (center-right)
    _draw_rock_mass(
        cv,
        top_pts=[(18, 16), (26, 15), (33, 17), (32, 20), (24, 21), (18, 19)],
        base_pts=[(17, 18), (33, 18), (34, 25), (28, 27), (19, 27), (16, 23)],
        ramp=kuro,
        seed=35,
        wet_y=21,
    )

    # Lush green sea-lettuce (aosa) draping wet crevices & mid shelves
    sea_lettuce = [
        (9, 18, 4), (11, 19, 5), (12, 20, 4), (10, 20, 3), (13, 21, 5), (8, 21, 3),
        (22, 13, 4), (23, 14, 5), (24, 14, 3), (25, 15, 4),
        (34, 17, 4), (35, 18, 5), (36, 19, 4), (37, 19, 3), (35, 20, 3),
        (20, 22, 5), (21, 23, 4), (22, 23, 5), (23, 24, 3), (19, 23, 3),
    ]
    for lx, ly, tone in sea_lettuce:
        cv.set(lx, ly, fol[tone])
        if cv.get(lx, ly + 1)[3] == 255 and tone >= 4:
            cv.set(lx, ly + 1, grn[2])

    # Crusty pale barnacle colonies along the mid-to-lower rock tidal belt (y=16..25)
    barnacle_clusters = [
        (6, 19), (7, 20), (8, 19), (7, 22), (9, 23), (11, 23), (12, 24), (14, 22), (15, 23),
        (16, 20), (17, 24), (18, 25), (25, 23), (26, 24), (27, 23), (29, 24), (30, 23),
        (31, 22), (33, 23), (37, 21), (38, 22), (39, 21), (40, 20), (41, 22),
    ]
    for bx, by in barnacle_clusters:
        if cv.get(bx, by)[3] == 255:
            cv.set(bx, by, cream[5] if (bx + by) % 2 == 0 else stone[6])
            if cv.get(bx + 1, by)[3] == 255 and (bx % 3 != 0):
                cv.set(bx + 1, by, cream[3])
            if cv.get(bx, by + 1)[3] == 255:
                cv.set(bx, by + 1, stone[3])

    # Crisp surf splash droplets lapping onto rock base
    for fx, fy in [(5, 23), (6, 24), (10, 26), (13, 26), (19, 27), (24, 27), (29, 27), (34, 26), (39, 25), (42, 23)]:
        cv.set(fx, fy, white[6])
        cv.set(fx + 1, fy, white[5])
    for fx, fy in [(8, 25), (16, 26), (22, 27), (32, 26), (37, 25)]:
        cv.set(fx, fy, coolw[5])

    return cv


# ---------------------------------------------------------------------------
# 2. jp-j05-sea-rock-arch (48x32, 3x2, C)
# ---------------------------------------------------------------------------
def gen_sea_rock_arch() -> Canvas:
    cv = Canvas(48, 32)
    stone = R["stone"]
    flag = R["flagstone"]
    kuro = R["kuro"]
    fol = R["foliage"]
    moss = R["moss"]
    glass = R["glass"]
    teal = R["teal"]
    white = R["white"]
    coolw = R["coolwhite"]

    # Water channel flowing under and around the arch (y=19..30)
    cv.ellipse(24, 25, 21, 5.2, glass[2])
    cv.ellipse(24, 23, 12, 5.0, teal[2])
    cv.rect(16, 18, 31, 26, glass[2])
    cv.rect(18, 19, 29, 25, teal[2])
    # Distant water shimmer inside arch opening
    cv.hline(19, 28, 18, glass[3])
    cv.hline(20, 27, 20, teal[3])
    cv.hline(21, 26, 22, teal[4])

    # Left pillar rock mass
    _draw_rock_mass(
        cv,
        top_pts=[(5, 10), (11, 6), (18, 6), (19, 11), (13, 14), (6, 13)],
        base_pts=[(5, 11), (19, 11), (18, 26), (13, 28), (6, 27), (3, 22)],
        ramp=stone,
        seed=12,
        wet_y=21,
    )

    # Right pillar rock mass
    _draw_rock_mass(
        cv,
        top_pts=[(29, 7), (36, 5), (42, 9), (43, 13), (36, 15), (29, 12)],
        base_pts=[(29, 11), (43, 11), (44, 23), (41, 27), (33, 28), (30, 25)],
        ramp=stone,
        seed=29,
        wet_y=21,
    )

    # Natural spanning rock arch bridge (3/4 top table + front arch brow + dark vault ceiling)
    arch_top = [(10, 7), (15, 4), (21, 5), (27, 3), (33, 5), (38, 7), (35, 11), (24, 10), (13, 11)]
    arch_front = [(12, 10), (36, 10), (34, 17), (30, 15), (24, 13), (18, 15), (14, 17)]
    cv.poly_fill(arch_front, stone[2])
    cv.poly_fill(arch_top, stone[5])

    # Texture & craggy vertical fissures on arch bridge
    for y in range(3, 18):
        for x in range(8, 41):
            c = cv.get(x, y)
            if c[3] == 0:
                continue
            h = _h(x // 2, y, 44)
            if y <= 10:
                # 3/4 top ledge of rock bridge
                tone = 5 if y <= 7 and x < 31 else (4 if y <= 9 else 3)
                if h % 5 == 0:
                    tone = min(6, tone + 1)
                elif h % 6 == 1:
                    tone = max(2, tone - 1)
                cv.set(x, y, flag[min(5, tone)] if h % 4 == 0 else stone[tone])
            elif y <= 16:
                # Front vertical face of arch lintel with natural crag joints
                if (x in (15, 32) and y >= 11) or (x == 22 and y in (11, 12)):
                    cv.set(x, y, stone[1])
                elif y == 11 and x < 32:
                    cv.set(x, y, stone[4] if h % 2 == 0 else stone[3])
                elif h % 3 == 0:
                    cv.set(x, y, flag[2] if x < 28 else stone[1])

    # Carve clean 3/4 arch tunnel opening & dark vault soffit
    for y in range(14, 27):
        half_w = 6 if y >= 18 else (5 if y >= 16 else (4 if y == 15 else 2))
        for x in range(24 - half_w, 24 + half_w + 1):
            if y <= 15:
                # Vaulted underside shadow of arch ceiling
                cv.set(x, y, kuro[0] if y == 14 else kuro[1])
            elif y <= 17:
                # 3/4 inner left pillar depth wall vs open water
                if x <= 24 - half_w + 2:
                    cv.set(x, y, stone[1])
                else:
                    cv.set(x, y, glass[1] if y == 16 else glass[3])
            else:
                # Open sea water flowing right through the arch!
                if x <= 24 - half_w + 1:
                    cv.set(x, y, kuro[2] if y < 23 else glass[2])
                else:
                    tone_c = teal[3] if (x + y) % 5 == 0 else (teal[2] if y < 23 else glass[3])
                    cv.set(x, y, tone_c)

    # Organic jagged wet volcanic tidal band + pale barnacles on lower pillars
    crm = R["cream"]
    for x in range(3, 45):
        wet_top = 20 + (_h(x // 2, 3, 61) % 3) - (1 if x in (8, 9, 36, 37) else 0)
        for y in range(wet_top, 28):
            cur = cv.get(x, y)
            if cur in stone or cur in flag:
                if y == wet_top and (x % 3 != 0):
                    cv.set(x, y, stone[1] if x > 24 else flag[1])
                else:
                    cv.set(x, y, kuro[1] if (x > 28 or y > wet_top + 2) else kuro[2])
        # Barnacle specks along tidal notch
        if x in (7, 10, 14, 16, 31, 35, 39, 41) and cv.get(x, wet_top + 2)[3] == 255:
            cv.set(x, wet_top + 2, crm[4] if x % 2 == 0 else stone[5])

    # Hardy coastal grass & turf dusting the top crown of the sea arch
    turf_patches = [
        (14, 5, 3), (15, 4, 4), (16, 5, 5), (17, 4, 4), (18, 5, 3), (19, 4, 5), (20, 5, 4),
        (21, 4, 3), (26, 4, 4), (27, 5, 5), (28, 4, 4), (29, 5, 3), (30, 5, 4), (31, 6, 3),
        (9, 8, 3), (10, 7, 4), (11, 8, 4), (35, 6, 4), (36, 7, 5), (37, 7, 3),
    ]
    for gx, gy, gt in turf_patches:
        cv.set(gx, gy, fol[gt])
        if gt >= 4 and gy >= 3:
            cv.set(gx, gy - 1, moss[gt] if gx % 2 == 0 else fol[gt - 1])
        cv.set(gx, gy + 1, fol[max(1, gt - 2)])

    # Foaming white tide swirling around pillar bases and streaming through the arch
    foam_lines = [
        (4, 25, 17), (19, 24, 28), (30, 25, 43),
        (7, 28, 16), (20, 27, 27), (32, 28, 40),
    ]
    for x0, fy, x1 in foam_lines:
        for x in range(x0, x1 + 1):
            h = _h(x, fy, 73)
            if h % 4 != 0:
                cv.set(x, fy, white[6] if h % 2 == 0 else coolw[5])
                if fy + 1 < 31 and h % 3 == 0:
                    cv.set(x, fy + 1, glass[5])
    # Sparkling wave crests inside the arch throat
    cv.hline(21, 25, 21, white[5])
    cv.hline(20, 23, 23, glass[6])
    cv.set(26, 22, white[6])

    return cv


# ---------------------------------------------------------------------------
# 3. jp-j05-driftwood-log-lg (48x16, 3x1, C)
# ---------------------------------------------------------------------------
def gen_driftwood_log_lg() -> Canvas:
    cv = Canvas(48, 16)
    kin = R["kinari"]
    crm = R["cream"]
    stn = R["stone"]
    strw = R["straw"]
    wd = R["wood"]
    dwd = R["darkwood"]
    pnk = R["pink"]
    aka = R["aka"]
    wht = R["white"]

    # Soft beach sand bed & drifted sand pockets around trunk base (y=9..14)
    for x in range(9, 44):
        yc = int(round(11.2 + 0.9 * math.sin((x - 6) * 0.14)))
        for y in range(yc, min(15, yc + 3)):
            tone = crm[4] if y == yc else (crm[3] if (x + y) % 2 == 0 else strw[4])
            cv.set(x, y, tone)

    # Ground contact shadow directly beneath the curved trunk
    for x in range(8, 43):
        yb = int(round(10.5 + 1.1 * math.sin((x - 6) * 0.11)))
        cv.set(x, min(14, yb + 1), stn[1])
        if 9 <= x <= 40:
            cv.set(x, min(14, yb), stn[0])

    # Main sun-bleached driftwood trunk cylinder (x=8..42), gently curved in 3/4 view
    for x in range(8, 43):
        yc = 7.4 + 1.1 * math.sin((x - 6) * 0.11)
        rad = 3.6 if x < 20 else (3.3 if x < 34 else 2.9)
        y_top = int(round(yc - rad))
        y_bot = int(round(yc + rad))
        for y in range(y_top, y_bot + 1):
            rel = (y - yc) / max(rad, 1.0)
            h = _h(x // 3, y, 51)
            if y == y_top:
                c = stn[2] if x > 30 else crm[2]
            elif y == y_bot:
                c = stn[0] if h % 3 == 0 else wd[1]
            elif rel < -0.35:
                # Sun-bleached silvery-cream top plane
                c = kin[5] if h % 3 != 0 else crm[6]
            elif rel < 0.15:
                # Upper-mid bleached grain with occasional split crack
                if (y == int(round(yc - 0.3)) and 14 <= x <= 29 and x % 5 != 0):
                    c = stn[2]  # weather check split along log
                else:
                    c = kin[4] if h % 2 == 0 else crm[4]
            elif rel < 0.62:
                c = kin[2] if h % 2 == 0 else stn[4]
            else:
                c = stn[2] if h % 2 == 0 else crm[1]
            cv.set(x, y, c)

    # Gnarled forked root prongs on the left end (x=2..10)
    # Upper root prong curving up-left
    for i, (rx, ry) in enumerate([(9, 5), (7, 4), (5, 3), (3, 2), (2, 3)]):
        cv.set(rx, ry, kin[5] if i < 3 else crm[5])
        cv.set(rx, ry + 1, kin[3])
        cv.set(rx, ry + 2, stn[2])
    # Lower root prong splaying down-left onto sand
    for i, (rx, ry) in enumerate([(9, 9), (7, 10), (5, 11), (3, 11), (2, 12)]):
        cv.set(rx, ry - 1, kin[4])
        cv.set(rx, ry, crm[3])
        cv.set(rx, ry + 1, stn[1])

    # Broken weathered branch stub protruding up-back around x=23..26
    cv.rect(23, 2, 26, 5, kin[4])
    cv.hline(23, 25, 2, kin[5])
    cv.set(24, 3, dwd[2])
    cv.set(25, 3, wd[3])
    cv.vline(22, 3, 5, stn[2])
    cv.vline(26, 3, 5, stn[1])

    # Hollowed dark heartwood end on the right (x=41..44, y=6..11) — 3/4 oval cut/hollow
    cv.ellipse(42.5, 8.5, 2.0, 2.6, crm[3])
    cv.ellipse(42.8, 8.6, 1.2, 1.7, dwd[1])
    cv.set(42, 8, wd[2])
    cv.set(44, 7, kin[4])

    # Drifted pale sand lapping slightly over lower log belly (x=17..23)
    for sx, sy in [(17, 11), (18, 11), (19, 10), (19, 11), (20, 11), (21, 11), (22, 12)]:
        cv.set(sx, sy, crm[5] if sy == 10 else crm[4])

    # Scattered colorful seashells along the sand!
    # 1) Pink scallop shell near left-front (x=11..13, y=12..13)
    cv.set(11, 12, pnk[4])
    cv.set(12, 12, pnk[5])
    cv.set(12, 13, pnk[3])
    cv.set(13, 13, stn[1])
    # 2) Crisp white spiral conch/whelk shell (x=28..30, y=12..13)
    cv.set(28, 12, wht[6])
    cv.set(29, 12, crm[5])
    cv.set(29, 13, kin[3])
    cv.set(30, 13, stn[1])
    # 3) Warm orange-coral clam shell on right (x=37..38, y=12..13)
    cv.set(37, 12, aka[6])
    cv.set(38, 12, aka[4])
    cv.set(38, 13, stn[1])
    # 4) Tiny pearl shell near upper-left sand (x=6, y=8)
    cv.set(6, 8, wht[5])
    cv.set(7, 8, crm[3])

    return cv


# ---------------------------------------------------------------------------
# 4. jp-j05-pine-windswept (48x64, 3x4, C, --urban-class tree-boulevard)
#    Gold Reference: mc-c-city-tree-keyaki.png (multi-layered needle clusters,
#    furrowed bark, grounded contact shadow — ZERO lollipop spheres!)
# ---------------------------------------------------------------------------
def _draw_pine_pad(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    seed: int,
    wind_shift: int = 2,
) -> None:
    """
    Sculpt an organic Japanese black pine (kuromatsu) needle cloud-pad (tana):
    billowed multi-tuft top crown, spiky radiating 2-4px pine needle clusters,
    flat windswept underside — NEVER a smooth oval sphere.
    """
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]

    # Sub-tuft centers forming an irregular bonsai cloud pad (5-7 sub-tufts per pad)
    tufts = [
        (cx - int(rx * 0.58), cy + 1, max(3, int(rx * 0.42)), max(3, int(ry * 0.68))),
        (cx - int(rx * 0.20), cy - int(ry * 0.30), max(3, int(rx * 0.48)), max(3, int(ry * 0.75))),
        (cx + int(rx * 0.22), cy - int(ry * 0.18), max(3, int(rx * 0.48)), max(3, int(ry * 0.72))),
        (cx + int(rx * 0.62) + wind_shift // 2, cy + 1, max(3, int(rx * 0.44)), max(3, int(ry * 0.64))),
        (cx, cy + int(ry * 0.18), max(4, int(rx * 0.68)), max(3, int(ry * 0.58))),
    ]

    mask = Canvas(cv.w, cv.h)
    for tx, ty, trx, try_ in tufts:
        for y in range(ty - try_ - 2, ty + try_ + 2):
            for x in range(tx - trx - 3, tx + trx + 4):
                if not (0 <= x < cv.w and 0 <= y < cv.h):
                    continue
                dx = (x - tx) / max(trx, 1)
                dy = (y - ty) / max(try_, 1)
                # Flatten bottom slightly for classic kuromatsu horizontal cloud pad
                if dy > 0.35:
                    dy *= 1.35
                # Spiky radiating pine-needle edge modulation (2-3px needle fascicles)
                ang_idx = int((math.atan2(y - ty, x - tx) + math.pi) * 5.5)
                spike = 0.18 if (_h(ang_idx, tx + ty, seed) % 2 == 0) else -0.08
                # Windward/leeward trailing needle tips to the right
                if x > tx and abs(y - ty) <= 2 and (_h(x, y, seed + 3) % 3 == 0):
                    spike += 0.22
                if dx * dx + dy * dy <= 1.0 + spike:
                    mask.set(x, y, grn[2])

    # Shade the pad using clustered 2-4px needle fascicles across 5 emerald/pine tones
    for y in range(max(0, cy - ry - 5), min(cv.h, cy + ry + 5)):
        for x in range(max(0, cx - rx - 5), min(cv.w, cx + rx + 7)):
            if mask.get(x, y)[3] == 0:
                continue
            is_top_edge = mask.get(x, y - 1)[3] == 0
            is_bot_edge = mask.get(x, y + 1)[3] == 0
            is_left_edge = mask.get(x - 1, y)[3] == 0
            is_right_edge = mask.get(x + 1, y)[3] == 0

            # Normalized position inside pad (top-left sunlit, bottom-right deep cool pine shadow)
            nx = (x - cx) / max(rx, 1)
            ny = (y - cy) / max(ry, 1)
            clust = _h(x // 2, (y + (x // 3)) // 2, seed) % 7

            if is_bot_edge or (is_right_edge and ny > 0.0):
                c = grn[0] if nx > -0.2 else fol[0]
            elif is_top_edge and nx < 0.35:
                c = grn[3] if clust < 3 else fol[3]
            elif is_left_edge and ny < 0.2:
                c = grn[2]
            else:
                light = -0.45 * nx - 0.85 * ny + (0.22 if clust in (0, 1) else (-0.22 if clust == 6 else 0.0))
                if light > 0.52:
                    c = grn[4] if clust % 2 == 0 else fol[5]
                elif light > 0.18:
                    c = grn[3] if clust % 3 != 0 else mid[4]
                elif light > -0.18:
                    c = grn[2] if clust % 2 == 0 else fol[2]
                elif light > -0.48:
                    c = grn[1] if clust % 2 == 0 else mid[2]
                else:
                    c = grn[0] if clust % 2 == 0 else fol[0]
            cv.set(x, y, c)

    # Add crisp 2-3px sunlit pine-needle fascicle highlights on upper-left sub-tufts
    for tx, ty, trx, try_ in tufts[:3]:
        hx = tx - max(1, trx // 3)
        hy = ty - max(1, try_ // 3)
        for dx, dy in [(0, 0), (1, 0), (2, -1), (-1, 1), (0, -1)]:
            if mask.get(hx + dx, hy + dy)[3] == 255 and mask.get(hx + dx, hy + dy - 1)[3] == 255:
                cv.set(hx + dx, hy + dy, grn[4] if (dx + dy) % 2 == 0 else mid[5])
        # Deep inter-tuft crevice shadow directly under upper sub-lobes
        sy = ty + max(1, try_ // 2)
        for sx in range(tx - trx // 2, tx + trx // 2 + 1):
            if mask.get(sx, sy)[3] == 255 and mask.get(sx, sy + 1)[3] == 255:
                cv.set(sx, sy, grn[0] if sx % 2 == 0 else grn[1])


def _draw_gnarled_limb(
    cv: Canvas,
    pts: list[tuple[int, int, float]],
) -> None:
    """Draw a wind-twisted kuromatsu trunk/bough with scaly plated bark texture."""
    dwd = R["darkwood"]
    wd = R["wood"]
    stn = R["stone"]

    # Interpolate dense samples along spline segments
    samples: list[tuple[float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for s in range(steps + 1):
            t = s / steps
            samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))

    mask = Canvas(cv.w, cv.h)
    rad_map: dict[tuple[int, int], tuple[float, float, float]] = {}
    for sx, sy, sr in samples:
        ir = int(math.ceil(sr)) + 1
        for y in range(int(sy) - ir, int(sy) + ir + 1):
            for x in range(int(sx) - ir, int(sx) + ir + 1):
                if 0 <= x < cv.w and 0 <= y < cv.h:
                    d = math.hypot(x - sx, y - sy)
                    if d <= sr:
                        mask.set(x, y, wd[2])
                        prev = rad_map.get((x, y))
                        if prev is None or sr > prev[2]:
                            rad_map[(x, y)] = (sx, sy, sr)

    for (x, y), (sx, sy, sr) in rad_map.items():
        is_edge = any(mask.get(x + dx, y + dy)[3] == 0 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        rel_x = (x - sx) / max(sr, 0.8)
        rel_y = (y - sy) / max(sr, 0.8)
        plate = _h(x // 2, y // 3, 88) % 6
        if is_edge:
            c = dwd[1] if (rel_x < 0 and rel_y < 0.2) else dwd[0]
        else:
            # Top-left sunlit scaly grey-brown kuromatsu bark plates + dark fissures
            lit = -0.6 * rel_x - 0.5 * rel_y
            if plate == 0:
                c = dwd[1]  # dark bark fissure between plates
            elif lit > 0.35:
                c = stn[4] if plate == 1 else wd[4]
            elif lit > -0.15:
                c = wd[3] if plate % 2 == 0 else dwd[4]
            else:
                c = dwd[2] if plate % 2 == 0 else dwd[1]
        cv.set(x, y, c)


def gen_pine_windswept() -> Canvas:
    cv = Canvas(48, 64)
    asp = R["asphalt"]
    kuro = R["kuro"]
    stn = R["stone"]
    crm = R["cream"]
    fol = R["foliage"]
    moss = R["moss"]

    # 1) Grounded 2-step opaque contact shadow (mc-c-city-tree-keyaki style, shifted right under windswept canopy)
    cv.ellipse(23, 58, 17.5, 4.2, asp[0])
    cv.ellipse(22, 58, 14.0, 3.1, kuro[0])
    # Jagged natural shadow edge tufts like keyaki reference
    for x in range(7, 41):
        if x % 2 == 0:
            if cv.get(x, 55)[3] == 255:
                cv.set(x, 54, asp[1])
            if cv.get(x, 61)[3] == 255:
                cv.set(x, 62, asp[0])

    # Small coastal granite boulder & sand/moss anchor beside root flare (x=6..15, y=51..59)
    _draw_rock_mass(
        cv,
        top_pts=[(7, 52), (11, 50), (15, 52), (14, 55), (8, 55)],
        base_pts=[(6, 54), (15, 54), (16, 59), (11, 60), (6, 58)],
        ramp=stn,
        seed=63,
    )
    for mx, my in [(10, 51), (11, 51), (12, 52), (18, 59), (25, 59)]:
        cv.set(mx, my, moss[3])
    for sx, sy in [(14, 60), (15, 60), (26, 60), (27, 59)]:
        cv.set(sx, sy, crm[4])

    # 2) Back/deep needle pads first (for true 3/4 depth behind trunk & front boughs)
    _draw_pine_pad(cv, cx=21, cy=14, rx=10, ry=5, seed=101, wind_shift=2)
    _draw_pine_pad(cv, cx=31, cy=21, rx=10, ry=5, seed=102, wind_shift=3)
    _draw_pine_pad(cv, cx=12, cy=23, rx=8, ry=4, seed=103, wind_shift=1)

    # 3) Dramatic wind-sculpted gnarled kuromatsu trunk & sweeping leeward boughs!
    # Grippy surface roots gripping rock & ground
    _draw_gnarled_limb(cv, [(11, 59, 1.5), (15, 56, 2.2), (18, 54, 3.4)])
    _draw_gnarled_limb(cv, [(26, 60, 1.4), (22, 57, 2.2), (19, 54, 3.2)])
    _draw_gnarled_limb(cv, [(18, 60, 1.6), (18, 56, 2.6)])

    # Main wind-bent trunk: leans slightly windward-left at base then sweeps gracefully rightwards!
    _draw_gnarled_limb(
        cv,
        [
            (18, 56, 3.8),
            (15, 48, 3.4),
            (15, 40, 3.0),
            (19, 32, 2.7),
            (23, 24, 2.3),
            (21, 16, 1.8),
            (18, 10, 1.3),
        ],
    )
    # Long dramatic lower windswept bough reaching right toward x=39
    _draw_gnarled_limb(
        cv,
        [
            (17, 38, 2.2),
            (24, 36, 1.9),
            (31, 37, 1.6),
            (37, 35, 1.2),
        ],
    )
    # Mid right windswept bough
    _draw_gnarled_limb(
        cv,
        [
            (21, 27, 1.9),
            (29, 25, 1.6),
            (36, 24, 1.2),
        ],
    )
    # Left counter-wind branch
    _draw_gnarled_limb(
        cv,
        [
            (16, 34, 1.7),
            (11, 31, 1.4),
            (9, 29, 1.1),
        ],
    )

    # 4) Foreground & crown layered kuromatsu emerald needle pads (leaving gnarled bark visible between tiers!)
    # High windswept apex crown pad
    _draw_pine_pad(cv, cx=18, cy=9, rx=9, ry=5, seed=201, wind_shift=2)
    # Upper-right sweeping crown pad
    _draw_pine_pad(cv, cx=28, cy=14, rx=9, ry=4, seed=202, wind_shift=3)
    # Upper-left compact windward pad
    _draw_pine_pad(cv, cx=11, cy=17, rx=7, ry=4, seed=203, wind_shift=1)
    # Lush mid-center overlapping needle pad (allows trunk below y=30 & crooked fork at x=19..22 to peek!)
    _draw_pine_pad(cv, cx=23, cy=22, rx=8, ry=4, seed=204, wind_shift=2)
    # Far-right wind-stretched middle bough pad
    _draw_pine_pad(cv, cx=36, cy=24, rx=8, ry=4, seed=205, wind_shift=3)
    # Lower-left counter-balance pad
    _draw_pine_pad(cv, cx=10, cy=30, rx=6, ry=4, seed=206, wind_shift=1)
    # Dramatic low leeward trailing bough pad sweeping right over the shadow!
    _draw_pine_pad(cv, cx=35, cy=35, rx=9, ry=4, seed=207, wind_shift=3)
    # Secondary tip tuft on lower right bough for authentic kuromatsu silhouette
    _draw_pine_pad(cv, cx=27, cy=38, rx=5, ry=3, seed=208, wind_shift=2)

    # Small coastal grass blades at trunk base
    for gx, gy in [(16, 59), (17, 58), (22, 59), (23, 58)]:
        cv.set(gx, gy, fol[3])
        cv.set(gx, gy - 1, fol[4])

    return cv


# ---------------------------------------------------------------------------
# 5. jp-j05-hydrangea-kamakura (48x32, 3x2, C)
# ---------------------------------------------------------------------------
def _draw_hydrangea_head(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    ramp: list[RGBA],
    hi_color: RGBA,
    seed: int,
) -> None:
    """Sculpt a plump hemispherical hydrangea flower cluster out of crisp 2x2/cross florets."""
    # Base shaded flower ball silhouette
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / max(rx, 1)
            dy = (y - cy) / max(ry, 1)
            bump = 0.12 if ((x + y) % 2 == 0) else -0.04
            if dx * dx + dy * dy <= 1.0 + bump:
                is_bot = dy > 0.45 or dx > 0.55
                cv.set(x, y, ramp[1] if is_bot else ramp[2])

    # Crisp individual 4-petal hydrangea florets arranged across the dome
    florets: list[tuple[int, int]] = []
    for fy in range(cy - ry + 1, cy + ry, 2):
        row_shift = 1 if ((fy - cy) // 2) % 2 != 0 else 0
        for fx in range(cx - rx + 1 + row_shift, cx + rx, 3):
            dx = (fx - cx) / max(rx, 1)
            dy = (fy - cy) / max(ry, 1)
            if dx * dx + dy * dy <= 0.88:
                florets.append((fx, fy))

    for fx, fy in florets:
        lit = (cx - fx) * 0.25 + (cy - fy) * 0.4
        if lit > 0.45:
            p_hi, p_mid, p_lo = hi_color, ramp[5], ramp[3]
        elif lit > -0.25:
            p_hi, p_mid, p_lo = ramp[5], ramp[4], ramp[2]
        else:
            p_hi, p_mid, p_lo = ramp[4], ramp[3], ramp[1]
        # 2x2 / mini-cross floret petals + tiny deep eye dot
        cv.set(fx, fy - 1, p_hi)
        cv.set(fx - 1, fy, p_hi if lit > 0 else p_mid)
        cv.set(fx + 1, fy, p_mid)
        cv.set(fx, fy + 1, p_lo)
        cv.set(fx, fy, ramp[2] if lit > 0 else ramp[1])


def gen_hydrangea_kamakura() -> Canvas:
    cv = Canvas(48, 32)
    asp = R["asphalt"]
    kuro = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    wd = R["wood"]
    blu = R["blue"]
    nvy = R["navy"]
    pnk = R["pink"]
    cw = R["coolwhite"]
    kin = R["kinari"]

    # Ground contact shadow
    cv.ellipse(24, 28, 20, 3.0, asp[1])
    cv.ellipse(24, 28, 16, 2.2, kuro[1])

    # Woody lower hydrangea stems peeking under front leaf skirt
    for sx in (13, 19, 25, 31, 35):
        cv.vline(sx, 24, 28, wd[2])
        cv.vline(sx + 1, 25, 28, wd[1])

    # Rich multi-lobed serrated green hydrangea leaf mound (x=3..44, y=4..28)
    leaf_lobes = [
        (11, 18, 8, 7), (18, 12, 9, 8), (29, 11, 9, 8), (37, 17, 8, 7),
        (24, 18, 12, 8), (14, 22, 9, 6), (33, 22, 9, 6), (24, 23, 10, 5),
    ]
    mask = Canvas(48, 32)
    for lx, ly, lrx, lry in leaf_lobes:
        for y in range(ly - lry - 1, ly + lry + 2):
            for x in range(lx - lrx - 1, lx + lrx + 2):
                if 0 <= x < 48 and 0 <= y < 30:
                    dx = (x - lx) / lrx
                    dy = (y - ly) / lry
                    serr = 0.14 if ((x + y * 2) % 3 == 0) else -0.05
                    if dx * dx + dy * dy <= 1.0 + serr:
                        mask.set(x, y, fol[2])

    for y in range(2, 30):
        for x in range(2, 46):
            if mask.get(x, y)[3] == 0:
                continue
            edge_b = mask.get(x, y + 1)[3] == 0
            edge_t = mask.get(x, y - 1)[3] == 0
            h = _h(x // 2, y // 2, 91) % 6
            if edge_b or y >= 26:
                c = fol[0] if (x + y) % 2 == 0 else grn[0]
            elif edge_t and y < 14:
                c = fol[4] if h < 3 else grn[3]
            else:
                lit = (22 - x) * 0.04 + (16 - y) * 0.12
                if lit > 0.55:
                    c = fol[5] if h == 0 else (fol[4] if h < 4 else grn[4])
                elif lit > 0.0:
                    c = fol[3] if h < 4 else grn[2]
                elif lit > -0.45:
                    c = fol[2] if h < 4 else grn[1]
                else:
                    c = fol[1] if h < 4 else fol[0]
            cv.set(x, y, c)

    # Distinct pointed broad hydrangea leaves sticking out around the rim & between blooms
    leaf_tips = [
        (5, 17, -1), (6, 22, -1), (11, 26, 0), (19, 27, 0), (28, 27, 0), (36, 26, 0),
        (42, 21, 1), (43, 16, 1), (24, 6, 0), (13, 8, -1), (35, 8, 1),
    ]
    for tx, ty, dir_x in leaf_tips:
        cv.set(tx, ty, fol[4])
        cv.set(tx + dir_x, ty, fol[5] if ty < 20 else fol[3])
        cv.set(tx, ty + 1, fol[2])

    # 9 Lush Kamakura Hydrangea Flower Heads (sky-blue, periwinkle-indigo, soft blush-pink)
    # Back/upper blooms
    _draw_hydrangea_head(cv, 17, 9, 5, 4, blu, cw[5], 1)     # Kamakura azure blue
    _draw_hydrangea_head(cv, 30, 9, 5, 4, nvy, blu[5], 2)    # Periwinkle indigo
    _draw_hydrangea_head(cv, 9, 15, 4, 4, pnk, kin[5], 3)    # Soft blush pink (left)
    _draw_hydrangea_head(cv, 39, 15, 4, 4, blu, cw[5], 4)    # Sky blue (right)
    # Mid & foreground plump blooms
    _draw_hydrangea_head(cv, 24, 15, 5, 4, blu, cw[5], 5)    # Hero central cobalt-azure bloom
    _draw_hydrangea_head(cv, 14, 20, 5, 4, nvy, blu[5], 6)   # Rich periwinkle-violet (front-left)
    _draw_hydrangea_head(cv, 33, 20, 5, 4, pnk, kin[5], 7)   # Soft rosy-pink (front-right)
    _draw_hydrangea_head(cv, 23, 23, 4, 3, nvy, nvy[5], 8)   # Lower center periwinkle cluster
    _draw_hydrangea_head(cv, 7, 22, 3, 3, blu, blu[5], 9)    # Small lower-left blue bud cluster

    # Tuck a few crisp sunlit green leaf tips overlapping flower edges for natural nesting
    for lx, ly in [(20, 12), (21, 12), (27, 12), (28, 13), (18, 18), (19, 19), (28, 19), (29, 18)]:
        cv.set(lx, ly, fol[4])
        cv.set(lx, ly + 1, fol[2])

    return cv


# ---------------------------------------------------------------------------
# 6. jp-j05-beach-grass-dune (48x16, 3x1, C)
# ---------------------------------------------------------------------------
def gen_beach_grass_dune() -> Canvas:
    cv = Canvas(48, 16)
    crm = R["cream"]
    strw = R["straw"]
    stn = R["stone"]
    mid = R["midori"]
    fol = R["foliage"]
    moss = R["moss"]
    pnk = R["pink"]
    wht = R["white"]
    yel = R["yellow"]

    # Low wind-drifted coastal sand hummock at base (x=3..45, y=10..15)
    for x in range(3, 45):
        top_y = 11 if 9 <= x <= 39 else (12 if 5 <= x <= 42 else 13)
        if 14 <= x <= 33 and (x // 4) % 2 == 0:
            top_y = 10
        for y in range(top_y, 15):
            if y == 14 and (x < 6 or x > 42):
                continue
            c = crm[5] if y == top_y else (crm[4] if (x + y) % 2 == 0 else strw[4])
            if y == 14:
                c = crm[2] if x % 2 == 0 else stn[3]
            cv.set(x, y, c)

    # Contact shadow pockets under grass crowns
    for sx in range(8, 40):
        if sx % 3 != 0:
            cv.set(sx, 12, crm[2] if sx % 2 == 0 else stn[2])

    # Creeping beach morning glory vine (hamahirugao) runners & heart-shaped green leaves along dune front
    vine_pts = [
        (7, 12), (9, 11), (12, 12), (15, 13), (18, 12), (22, 13),
        (26, 12), (30, 13), (34, 12), (38, 12), (41, 13),
    ]
    for i in range(len(vine_pts) - 1):
        cv.line(vine_pts[i][0], vine_pts[i][1], vine_pts[i + 1][0], vine_pts[i + 1][1], fol[2])
    for lx, ly in [(8, 12), (14, 12), (19, 13), (24, 12), (29, 12), (35, 13), (40, 12)]:
        cv.set(lx, ly, fol[4])
        cv.set(lx + 1, ly, fol[3])
        cv.set(lx, ly + 1, fol[1])

    # Wind-swept arching sea-oats grass tufts (3 natural clumps bending gracefully rightwards)
    blades = [
        # Left clump (root x=9..15)
        (10, 11, 6, 4, mid[4]), (11, 11, 9, 2, mid[5]), (12, 11, 15, 2, fol[4]),
        (13, 11, 18, 4, mid[3]), (14, 11, 19, 6, moss[3]), (9, 12, 4, 7, mid[3]),
        # Center main clump (root x=20..28)
        (20, 11, 17, 3, mid[4]), (21, 11, 24, 1, mid[5]), (23, 11, 28, 1, fol[4]),
        (24, 11, 31, 3, mid[5]), (25, 11, 33, 5, fol[3]), (26, 11, 34, 7, mid[2]),
        (22, 11, 20, 4, moss[4]),
        # Right clump (root x=32..39)
        (32, 11, 30, 4, mid[4]), (34, 11, 38, 2, mid[5]), (35, 11, 42, 3, fol[4]),
        (36, 11, 44, 6, mid[3]), (38, 12, 45, 8, moss[3]),
    ]
    for x0, y0, x1, y1, col in blades:
        xm = (x0 + x1) // 2 + (1 if x1 >= x0 else -1)
        ym = min(y0, y1) + 1
        # Quadratic Bezier arc for organic wind-bent grass blade
        for step in range(14):
            t = step / 13.0
            bx = int(round((1 - t) ** 2 * x0 + 2 * (1 - t) * t * xm + t ** 2 * x1))
            by = int(round((1 - t) ** 2 * y0 + 2 * (1 - t) * t * ym + t ** 2 * y1))
            shade = fol[1] if step < 3 else col
            cv.set(bx, by, shade)

    # Golden sea-oat seed plumes (panicles) nodding at tips of tall stalks!
    oat_heads = [(15, 2), (24, 1), (29, 1), (39, 2), (42, 3)]
    for ox, oy in oat_heads:
        cv.set(ox, oy, strw[5])
        cv.set(ox + 1, oy, crm[5])
        cv.set(ox + 1, oy + 1, strw[3])
        cv.set(ox + 2, oy + 1, strw[4])

    # Delicate pink beach morning glories (hamahirugao — crisp trumpet blossoms with pale star center!)
    blossoms = [(11, 11), (17, 10), (27, 11), (36, 10)]
    for bx, by in blossoms:
        # 3x3 / cross pink funnel corolla
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1)]:
            cv.set(bx + dx, by + dy, pnk[5] if dy <= 0 and dx <= 0 else pnk[4])
        cv.set(bx + 1, by + 1, pnk[2])
        # Crisp white/pale-yellow trumpet throat center
        cv.set(bx, by, wht[6])
        cv.set(bx, by + 1, pnk[3])
    # One unopened pink spiral bud
    cv.set(41, 11, pnk[4])
    cv.set(41, 12, yel[4])

    return cv


# ---------------------------------------------------------------------------
# 7. jp-j05-tidepool-starfish (32x32, 2x2, C)
# ---------------------------------------------------------------------------
def gen_tidepool_starfish() -> Canvas:
    cv = Canvas(32, 32)
    kuro = R["kuro"]
    stn = R["stone"]
    crm = R["cream"]
    kin = R["kinari"]
    teal = R["teal"]
    glass = R["glass"]
    fol = R["foliage"]
    red = R["red"]
    org = R["orange"]
    wht = R["white"]

    # 1) Outer irregular volcanic rock basin (x=1..30, y=2..30)
    for y in range(2, 31):
        for x in range(1, 31):
            dx = (x - 15.5) / 14.2
            dy = (y - 16.2) / 13.6
            ang = int((math.atan2(y - 16, x - 15.5) + math.pi) * 4.5)
            jag = 0.12 if (_h(ang, 1, 77) % 2 == 0) else -0.06
            r2 = dx * dx + dy * dy
            if r2 <= 1.0 + jag:
                # Sunlit 3/4 top rock rim vs outer wet basalt slope
                h = _h(x // 2, y // 2, 78) % 5
                if r2 > 0.84:
                    c = kuro[0] if (y > 16 or x > 18) else kuro[1]
                elif y < 13 and x < 22:
                    c = kuro[5] if h == 0 else (kuro[4] if h < 4 else kuro[3])
                else:
                    c = kuro[3] if h < 3 else kuro[2]
                cv.set(x, y, c)

    # 2) Carve inner tidepool basin with a 3-4px 3/4 north submerged rock wall!
    pool_mask = Canvas(32, 32)
    for y in range(7, 26):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.2
            dy = (y - 16.5) / 8.6
            lobe = 0.12 * math.sin(x * 0.45) + 0.08 * math.cos(y * 0.5)
            if dx * dx + dy * dy <= 0.96 + lobe:
                pool_mask.set(x, y, teal[2])

    for y in range(6, 27):
        for x in range(4, 28):
            if pool_mask.get(x, y)[3] == 0:
                # Highlight crisp inner rock lip just north/west of pool
                if pool_mask.get(x, y + 1)[3] == 255 and cv.get(x, y)[3] == 255:
                    cv.set(x, y, kuro[5] if x < 20 else kuro[4])
                continue

            # Measure vertical distance from north rim of pool -> 3/4 vertical inner rock cliff (3px)!
            wall_d = 0
            for d in range(1, 5):
                if pool_mask.get(x, y - d)[3] == 0:
                    wall_d = d
                    break

            if wall_d == 1:
                cv.set(x, y, kuro[1])  # wet vertical rock lip above waterline
            elif wall_d == 2:
                cv.set(x, y, teal[0])  # submerged dark rock shelf
            elif wall_d == 3:
                cv.set(x, y, teal[1])  # shallow shelf step
            else:
                # Sparkling turquoise water graded shallower toward sunny center-right
                dist_c = math.hypot((x - 15.0) / 8.0, (y - 18.0) / 6.0)
                if dist_c < 0.48:
                    c = teal[4] if (x + y) % 3 != 0 else teal[3]
                elif dist_c < 0.78:
                    c = teal[3] if (x + y) % 2 == 0 else glass[4]
                else:
                    c = teal[2]
                cv.set(x, y, c)

    # Wet green sea-moss & pale barnacles clinging around the rock rim
    for mx, my in [(5, 11), (6, 12), (4, 15), (5, 16), (25, 20), (26, 19), (24, 22), (11, 26), (12, 26)]:
        if cv.get(mx, my)[3] == 255:
            cv.set(mx, my, fol[3] if (mx + my) % 2 == 0 else fol[4])
    for bx, by in [(8, 7), (9, 7), (22, 8), (23, 9), (7, 23), (8, 24), (20, 26), (21, 25)]:
        if cv.get(bx, by)[3] == 255:
            cv.set(bx, by, crm[5] if bx % 2 == 0 else stn[5])

    # 3) Crimson 5-armed starfish resting clearly in the turquoise pool (center-left x=11, y=17)
    sx, sy = 11, 17
    star_arms = [
        (0, -1), (0, -2), (0, -3),       # top arm
        (-1, -1), (-2, -1), (-3, -1),    # upper-left arm
        (1, -1), (2, 0), (3, 0),         # upper-right arm
        (-1, 1), (-2, 2),                # lower-left arm
        (1, 1), (2, 2),                  # lower-right arm
    ]
    # Subtle underwater shadow 1px down-right
    for ax, ay in star_arms:
        cv.set(sx + ax + 1, sy + ay + 1, teal[1])
    cv.set(sx, sy, red[4])
    cv.set(sx, sy + 1, red[2])
    for i, (ax, ay) in enumerate(star_arms):
        tip = abs(ax) >= 2 or abs(ay) >= 2
        cv.set(sx + ax, sy + ay, red[3] if tip and ay >= 0 else (red[4] if not tip else red[2]))
    cv.set(sx, sy - 1, red[5])  # sunlit central disc bump

    # Smaller bright orange-coral baby starfish at (18, 21)
    for dx, dy, col in [(0, 0, org[5]), (0, -1, org[4]), (-1, 0, org[4]), (1, 0, org[3]), (-1, 1, org[3]), (1, 1, org[2])]:
        cv.set(18 + dx, 21 + dy, col)

    # Tiny seashells nestled on pool bed (x=14..15, y=22 and x=9, y=13)
    cv.set(14, 22, crm[6])
    cv.set(15, 22, kin[4])
    cv.set(8, 13, wht[5])
    cv.set(9, 13, crm[4])

    # 4) Peeking red shore crab (isogani) perched half-out of water on right rock shelf (x=21..26, y=12..15)!
    # Carapace
    cv.rect(22, 13, 24, 14, red[3])
    cv.set(22, 13, red[4])
    cv.set(24, 14, red[1])
    # Tiny dark eye stalks facing pool
    cv.set(22, 12, kuro[0])
    cv.set(24, 12, kuro[0])
    # Two raised red pincers!
    cv.set(20, 12, red[4])
    cv.set(21, 13, red[2])
    cv.set(25, 11, red[4])
    cv.set(25, 12, red[3])
    # Tiny crab legs gripping rock
    cv.set(25, 14, red[2])
    cv.set(26, 15, red[1])
    cv.set(21, 15, red[2])

    # 5) Crisp sparkling turquoise surface water glints!
    for gx, gy in [(14, 13), (15, 13), (19, 16), (20, 16), (11, 22), (16, 15)]:
        cv.set(gx, gy, wht[6] if gx % 2 == 0 else teal[5])

    return cv


# ---------------------------------------------------------------------------
# 8. jp-j05-seagull-pilings (48x32, 3x2, C)
# ---------------------------------------------------------------------------
def _draw_piling(cv: Canvas, cx: int, top_y: int, bot_y: int, rx: int = 4) -> None:
    """Draw a 3/4 cylindrical weathered timber harbor piling with >=4px oval top cap, algae, and barnacles."""
    wd = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    crm = R["cream"]
    stn = R["stone"]
    fol = R["foliage"]
    moss = R["moss"]

    # Vertical cylindrical shaft
    for y in range(top_y + 2, bot_y + 1):
        for x in range(cx - rx, cx + rx + 1):
            rel = (x - cx) / max(rx, 1)
            h = _h(x, y // 2, cx * 7) % 5
            if x == cx - rx:
                c = dwd[2]
            elif x == cx + rx:
                c = dwd[0]
            elif rel < -0.25:
                c = wd[4] if h != 0 else wd[3]
            elif rel < 0.35:
                c = wd[3] if h != 1 else dwd[3]
            else:
                c = dwd[2] if h != 0 else dwd[1]
            # Vertical timber check crack
            if x == cx + 1 and (y + cx) % 5 != 0:
                c = dwd[1]
            # Damp green algae belt near waterline
            if bot_y - 5 <= y <= bot_y - 2 and h < 3:
                c = fol[2] if rel < 0 else fol[1]
            elif y >= bot_y - 2:
                c = dwd[1] if rel < 0 else dwd[0]
            cv.set(x, y, c)

    # 3/4 elliptical weathered wood end-grain top cap (4px tall: top_y .. top_y+3)
    for dy in range(4):
        span = rx - 1 if dy in (0, 3) else rx
        for x in range(cx - span, cx + span + 1):
            if dy == 0:
                c = ced[4] if x <= cx else ced[3]
            elif dy == 3:
                c = ced[5] if x <= cx else wd[4]  # crisp 3/4 front rim of top cap
            else:
                ring = abs(x - cx)
                c = ced[3] if ring == 1 else (ced[5] if x <= cx else ced[4])
            cv.set(x, top_y + dy, c)
    # 1px under-rim shadow below oval cap
    for x in range(cx - rx + 1, cx + rx):
        cv.set(x, top_y + 4, dwd[2] if x < cx else dwd[1])

    # Crusty pale barnacles clinging near tidal waterline
    for bx, by in [
        (cx - rx + 1, bot_y - 3), (cx - 1, bot_y - 2), (cx + 1, bot_y - 3),
        (cx + rx - 1, bot_y - 2), (cx, bot_y - 1), (cx - 2, bot_y - 1),
    ]:
        cv.set(bx, by, crm[5] if (bx + by) % 2 == 0 else stn[5])
    # Moss/algae spot
    cv.set(cx - 2, bot_y - 4, moss[3])


def _draw_seagull(cv: Canvas, gx: int, gy: int, facing: int = -1) -> None:
    """
    Draw a crisp white seagull perched on a piling top (gy = foot contact y).
    facing = -1 (left) or +1 (right). Leaves the oval wood piling cap visible around feet!
    """
    wht = R["white"]
    cw = R["coolwhite"]
    kuro = R["kuro"]
    yel = R["yellow"]
    org = R["orange"]
    f = facing

    # Webbed orange feet standing on center of wood top cap
    cv.set(gx, gy, org[3])
    cv.set(gx - f, gy, org[4])
    cv.set(gx, gy - 1, org[3])

    # Plump white lower belly & undertail
    for dx in range(-3, 4):
        cv.set(gx + dx, gy - 2, wht[4] if dx * f < 0 else wht[5])
    for dx in range(-4, 4):
        cv.set(gx + dx, gy - 3, wht[5] if dx * f >= 0 else cw[3])
    for dx in range(-3, 4):
        cv.set(gx + dx, gy - 4, wht[6] if dx * f >= 0 else cw[2])

    # Slate-grey folded mantle/wing on back side + dark primary wingtips extending past tail!
    for wy, tones in [
        (gy - 4, [cw[2], cw[1], kuro[5]]),
        (gy - 3, [cw[1], kuro[5], kuro[3]]),
    ]:
        for i, col in enumerate(tones):
            cv.set(gx - f * (1 + i), wy, col)
    # Crisp dark primary wingtips & tail tip
    cv.set(gx - f * 4, gy - 3, kuro[2])
    cv.set(gx - f * 5, gy - 3, kuro[1])
    cv.set(gx - f * 5, gy - 2, wht[5])

    # Upright white breast, neck & rounded head
    for dy in (-5, -6, -7):
        cv.set(gx + f * 1, gy + dy, wht[6])
        cv.set(gx + f * 2, gy + dy, wht[6])
        cv.set(gx, gy + dy, wht[5] if dy > -7 else cw[4])
    # Rounded crown
    cv.set(gx + f * 1, gy - 8, wht[6])
    cv.set(gx + f * 2, gy - 8, wht[5])

    # Dark bead eye
    cv.set(gx + f * 2, gy - 7, kuro[0])

    # Crisp yellow-orange gull beak
    cv.set(gx + f * 3, gy - 7, yel[4])
    cv.set(gx + f * 4, gy - 7, org[3])
    cv.set(gx + f * 3, gy - 6, org[2])


def gen_seagull_pilings() -> Canvas:
    cv = Canvas(48, 32)
    glass = R["glass"]
    teal = R["teal"]
    wht = R["white"]
    cw = R["coolwhite"]
    strw = R["straw"]
    crm = R["cream"]

    # Rippling harbor water base around all three pilings (y=22..30)
    cv.ellipse(24, 26, 21, 4.5, glass[2])
    cv.ellipse(11, 26, 9, 3.6, glass[1])
    cv.ellipse(24, 25, 10, 3.6, teal[1])
    cv.ellipse(37, 27, 9, 3.4, glass[1])

    # Three staggered weathered wooden harbor pilings
    # Center-back tallest piling
    _draw_piling(cv, cx=24, top_y=9, bot_y=25, rx=4)
    # Left medium piling
    _draw_piling(cv, cx=11, top_y=12, bot_y=26, rx=4)
    # Right foreground shorter piling
    _draw_piling(cv, cx=37, top_y=14, bot_y=27, rx=4)

    # Weathered hemp mooring rope wrap around center & right pilings with slack catenary loop!
    for rx in range(20, 29):
        cv.set(rx, 16, strw[4] if rx < 25 else strw[2])
        cv.set(rx, 17, strw[2] if rx < 25 else strw[1])
    for rx in range(33, 42):
        cv.set(rx, 19, strw[4] if rx < 38 else strw[2])
        cv.set(rx, 20, crm[2] if rx < 37 else strw[1])
    # Slack rope sagging naturally between center and right pilings
    rope_arc = [(28, 17), (29, 19), (30, 20), (31, 21), (32, 20), (33, 19)]
    for ax, ay in rope_arc:
        cv.set(ax, ay, strw[3])
        cv.set(ax, ay + 1, strw[1])

    # Perched crisp white seagulls!
    # 1) Left piling gull facing right
    _draw_seagull(cv, gx=11, gy=13, facing=1)
    # 2) Tall center piling gull facing left
    _draw_seagull(cv, gx=24, gy=10, facing=-1)
    # 3) Right piling gull facing right out to sea
    _draw_seagull(cv, gx=37, gy=15, facing=1)

    # Crisp concentric harbor water ripples & white wave glints around piling bases
    for cx_p, by_p in [(11, 26), (24, 25), (37, 27)]:
        cv.hline(cx_p - 6, cx_p - 3, by_p, glass[5])
        cv.hline(cx_p + 3, cx_p + 6, by_p, glass[4])
        cv.hline(cx_p - 4, cx_p + 4, by_p + 1, wht[5])
        cv.set(cx_p - 2, by_p + 1, wht[6])
        cv.set(cx_p + 2, by_p + 1, cw[5])
        if by_p + 2 < 31:
            cv.hline(cx_p - 5, cx_p + 5, by_p + 2, teal[3])

    return cv


# ---------------------------------------------------------------------------
# 9. jp-j05-salt-bush-fence (64x16, 4x1, C)
# ---------------------------------------------------------------------------
def gen_salt_bush_fence() -> Canvas:
    cv = Canvas(64, 16)
    strw = R["straw"]
    crm = R["cream"]
    kin = R["kinari"]
    wd = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    kuro = R["kuro"]
    mid = R["midori"]
    moss = R["moss"]
    fol = R["foliage"]
    stn = R["stone"]

    # 1) Back contact shadow along sand base
    cv.hline(2, 61, 13, stn[2])
    cv.hline(3, 60, 14, crm[2])

    # 2) Woven vertical & diagonal bamboo/reed windbreak slats (x=2..61, y=3..13)
    for x in range(2, 62):
        # Natural jagged reed top line (y=2 or 3)
        y_top = 2 if (x % 3 != 1) else 3
        if x % 7 == 0:
            y_top = 3
        for y in range(y_top, 14):
            # Leave realistic narrow wind-filtering slits every 4th column between slats
            if x % 4 == 3 and (y % 3 == 1) and y not in (5, 9):
                continue
            slat_id = x // 2
            h = _h(slat_id, y // 3, 19) % 6
            if x % 2 == 0:
                # Lit bamboo slat edge
                if h == 0:
                    c = mid[5]  # slightly greenish weathered bamboo culm
                elif h < 4:
                    c = strw[4] if y < 8 else strw[3]
                else:
                    c = crm[4]
            else:
                # Shaded bamboo groove
                c = strw[2] if y < 9 else strw[1]
                if h == 1:
                    c = moss[2]
            # Bamboo node joints
            if (y + slat_id) % 5 == 0 and x % 2 == 0:
                c = strw[2]
            cv.set(x, y, c)

    # 3) Horizontal split-bamboo cross-rails (top rail y=5..6, lower rail y=9..10)
    for ry in (5, 9):
        for x in range(1, 63):
            cv.set(x, ry, strw[5] if (x // 4) % 2 == 0 else crm[5])
            cv.set(x, ry + 1, strw[2] if (x // 4) % 2 == 0 else strw[3])

    # 4) Sturdy vertical round cedar stakes with 3/4 top caps & dark hemp rope lashings (shuro-nawa)
    posts_x = [5, 18, 32, 46, 58]
    for px in posts_x:
        # 3px wide stake (px-1 .. px+1), y=1..14
        cv.hline(px - 1, px + 1, 1, ced[5])  # 3/4 rounded stake top cap
        cv.set(px + 1, 1, ced[4])
        cv.hline(px - 1, px + 1, 2, ced[3])
        for y in range(3, 14):
            cv.set(px - 1, y, wd[4])
            cv.set(px, y, wd[3])
            cv.set(px + 1, y, dwd[2])
        # Black palm-fiber rope X-lashings at rail intersections (y=5..6 and y=9..10)
        for ly in (5, 9):
            cv.set(px - 1, ly, kuro[1])
            cv.set(px, ly, kuro[2])
            cv.set(px + 1, ly, kuro[0])
            cv.set(px, ly + 1, kuro[1])

    # 5) Wind-blown pale beach sand half-drifting across the lower fence (y=8..15)!
    for x in range(1, 63):
        # Organic undulating wind-drift crest (rises up to y=8..9 in two natural dune waves!)
        wave = 2.1 * math.sin((x - 4) * 0.13) + 1.1 * math.cos(x * 0.27)
        crest_y = int(round(10.6 - max(-1.2, min(2.6, wave))))
        for y in range(crest_y, 15):
            if y == 14 and (x in (1, 2, 61, 62)):
                continue
            if y == crest_y:
                c = kin[5] if x % 3 != 0 else crm[6]
            elif y == crest_y + 1:
                c = crm[5] if (x + y) % 2 == 0 else kin[4]
            elif y < 14:
                c = crm[4] if (x // 2 + y) % 2 == 0 else strw[5]
            else:
                c = crm[3] if x % 2 == 0 else crm[2]
            cv.set(x, y, c)

    # Small hardy coastal salt-bush / beach plant shoots sprouting out of the drifted sand!
    bush_spots = [(11, 11), (26, 12), (40, 10), (53, 12)]
    for bx, by in bush_spots:
        cv.set(bx, by, fol[3])
        cv.set(bx - 1, by - 1, mid[5])
        cv.set(bx, by - 1, fol[4])
        cv.set(bx + 1, by, mid[3])
        cv.set(bx + 1, by + 1, crm[2])

    return cv


# ---------------------------------------------------------------------------
# 10. jp-j05-coastal-jizo-sea (32x32, 2x2, C)
# ---------------------------------------------------------------------------
def gen_coastal_jizo_sea() -> Canvas:
    cv = Canvas(32, 32)
    ibu = R["ibushi"]
    stn = R["stone"]
    kuro = R["kuro"]
    crm = R["cream"]
    kin = R["kinari"]
    aka = R["aka"]
    red = R["red"]
    pnk = R["pink"]
    moss = R["moss"]
    fol = R["foliage"]
    strw = R["straw"]
    yel = R["yellow"]
    wht = R["white"]
    blu = R["blue"]

    # 1) Ground contact shadow & rough coastal rock base slab (x=3..28, y=22..30)
    cv.ellipse(16, 28, 12.5, 2.8, kuro[1])
    _draw_rock_mass(
        cv,
        top_pts=[(6, 22), (16, 20), (26, 22), (25, 26), (16, 27), (7, 26)],
        base_pts=[(5, 24), (27, 24), (28, 28), (22, 30), (9, 30), (4, 28)],
        ramp=stn,
        seed=55,
    )

    # 2) 3/4 Carved stone lotus/plinth pedestal (x=8..23, y=18..25)
    # Visible 4px 3/4 top plinth table (y=18..21) + carved front lotus petals (y=22..25)
    cv.rect(9, 18, 22, 21, ibu[5])
    cv.hline(10, 21, 18, ibu[6])
    cv.hline(9, 22, 21, ibu[6])  # crisp front 3/4 lip
    cv.vline(8, 19, 24, ibu[3])
    cv.vline(23, 19, 24, ibu[1])
    # Front carved lotus-petal apron (y=22..24)
    cv.rect(9, 22, 22, 24, ibu[3])
    cv.hline(9, 22, 22, ibu[2])  # eave shadow under top lip
    for lx in (11, 14, 17, 20):
        cv.set(lx, 23, ibu[5])
        cv.set(lx + 1, 23, ibu[4])
        cv.set(lx, 24, ibu[2])
    cv.hline(9, 22, 25, ibu[1])

    # Coastal moss & white sea-salt patina on pedestal corners
    for mx, my in [(8, 24), (9, 24), (10, 25), (22, 25), (6, 26), (7, 27)]:
        cv.set(mx, my, moss[3] if (mx + my) % 2 == 0 else fol[2])
    for sx, sy in [(21, 19), (22, 20), (20, 23)]:
        cv.set(sx, sy, kin[5])

    # 3) Salt-weathered stone Jizo Bosatsu statue (x=10..21, y=3..20)
    # Robed body tapering upward gently
    for y in range(11, 21):
        half = 4 if y < 14 else 5
        for x in range(16 - half, 16 + half):
            if x == 16 - half:
                c = ibu[3]
            elif x == 16 + half - 1:
                c = ibu[1]
            elif x < 16:
                c = ibu[5] if (x + y) % 4 != 0 else ibu[6]
            else:
                c = ibu[4] if x < 18 else ibu[2]
            # Carved monk robe fold line
            if x == 15 and y >= 15:
                c = ibu[3]
            if x == 17 and y >= 16:
                c = ibu[2]
            cv.set(x, y, c)

    # Rounded salt-weathered stone head (x=12..19, y=3..10) with strong 3/4 sunlit crown!
    for y in range(3, 11):
        span = 2 if y == 3 else (3 if y in (4, 10) else 4)
        for x in range(16 - span, 16 + span):
            is_rim = (x == 16 - span) or (x == 16 + span - 1) or (y == 3)
            if is_rim:
                c = ibu[4] if (y <= 5 and x < 17) else (ibu[2] if x < 17 else ibu[1])
            elif y <= 5 and x <= 16:
                c = ibu[7] if (x == 14 and y == 4) else ibu[6]  # 3/4 sunlit head top!
            elif x <= 16:
                c = ibu[5]
            else:
                c = ibu[4] if x <= 17 else ibu[3]
            cv.set(x, y, c)
    # Long gentle Jizo earlobes
    cv.vline(11, 6, 8, ibu[4])
    cv.vline(20, 6, 8, ibu[2])
    # Serene closed curved eyes & peaceful smile (gazing slightly sea-ward 3/4 front-right)
    cv.set(14, 7, ibu[2])
    cv.set(15, 7, ibu[1])
    cv.set(17, 7, ibu[1])
    cv.set(18, 7, ibu[2])
    cv.set(16, 9, ibu[2])

    # 4) Sun-faded red/vermilion cloth bib (yodarekake) draped warmly over Jizo's chest (y=10..16)!
    bib_rows = [
        (10, 12, 19),
        (11, 12, 19),
        (12, 12, 19),
        (13, 13, 18),
        (14, 13, 18),
        (15, 14, 17),
    ]
    for by, bx0, bx1 in bib_rows:
        for bx in range(bx0, bx1 + 1):
            if by == 10:
                c = red[3] if bx < 16 else red[2]  # collar tie string
            elif bx == bx0:
                c = aka[5]
            elif bx == bx1:
                c = red[2]
            elif by <= 12 and bx <= 16:
                c = aka[6] if (bx + by) % 3 == 0 else aka[5]  # sun-bleached coral-red cloth!
            elif bx <= 16:
                c = aka[4]
            else:
                c = red[3]
            cv.set(bx, by, c)
    # Joined stone prayer hands (gassho) peeking gently at bottom of bib (x=15..16, y=14..15)
    cv.set(15, 15, ibu[6])
    cv.set(16, 15, ibu[4])

    # Small weathered pilgrim staff (shakujo) held upright on Jizo's right side (x=20..21, y=9..20)
    cv.vline(20, 11, 20, strw[2])
    cv.set(20, 9, yel[4])
    cv.set(20, 10, yel[3])
    cv.set(21, 10, strw[3])

    # 5) Coastal shell, stacked pebble cairn & wild hydrangea sprig offerings on plinth & base!
    # Stacked pebble cairn (sai-no-kawara) on left plinth (x=8..10, y=17..20)
    cv.rect(8, 19, 10, 20, ibu[4])
    cv.set(8, 19, ibu[6])
    cv.set(9, 18, kuro[5])
    cv.set(9, 17, crm[5])

    # Pink scallop shell & white spiral shell offerings at Jizo's feet (y=20..21 & base rock y=25..26)
    cv.set(12, 20, pnk[5])
    cv.set(13, 20, pnk[4])
    cv.set(18, 20, wht[6])
    cv.set(19, 20, crm[5])
    # Foreground base offerings: scallop shell, smooth pebble, tiny blue Kamakura hydrangea sprig
    cv.set(10, 26, pnk[4])
    cv.set(11, 26, crm[6])
    cv.set(21, 25, blu[4])
    cv.set(22, 25, blu[5])
    cv.set(22, 26, fol[3])
    cv.set(15, 26, crm[5])
    cv.set(16, 26, stn[5])

    return cv


SPECS: list[tuple[str, str, Callable[[], Canvas]]] = [
    ("jp-j05-sea-rocks-barnacle", "48x32 (3x2, C) Volcanic rocks, barnacles & surf", gen_sea_rocks_barnacle),
    ("jp-j05-sea-rock-arch", "48x32 (3x2, C) Natural coastal sea arch & tide", gen_sea_rock_arch),
    ("jp-j05-driftwood-log-lg", "48x16 (3x1, C) Bleached driftwood & seashells", gen_driftwood_log_lg),
    ("jp-j05-pine-windswept", "48x64 (3x4, C, tree-boulevard) Kuromatsu pine", gen_pine_windswept),
    ("jp-j05-hydrangea-kamakura", "48x32 (3x2, C) Kamakura blue/pink hydrangeas", gen_hydrangea_kamakura),
    ("jp-j05-beach-grass-dune", "48x16 (3x1, C) Sea-oats grass & morning glories", gen_beach_grass_dune),
    ("jp-j05-tidepool-starfish", "32x32 (2x2, C) Turquoise tidepool, starfish & crab", gen_tidepool_starfish),
    ("jp-j05-seagull-pilings", "48x32 (3x2, C) Barnacled pilings & white seagulls", gen_seagull_pilings),
    ("jp-j05-salt-bush-fence", "64x16 (4x1, C) Sand-drifted bamboo beach fence", gen_salt_bush_fence),
    ("jp-j05-coastal-jizo-sea", "32x32 (2x2, C) Salt-weathered seaside Jizo & shells", gen_coastal_jizo_sea),
]


def save_piece(cv: Canvas, name: str) -> Path:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    # Programmatic pre-save palette & alpha lock check
    for y in range(cv.h):
        for x in range(cv.w):
            r, g, b, a = cv.get(x, y)
            assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black pixel at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette RGB {(r, g, b)} at ({x},{y})"
    out = PIECES_DIR / f"{name}.png"
    cv.img.save(out)
    return out


def draw_checkerboard(target: Image.Image, x0: int, y0: int, w: int, h: int, cell: int = 8) -> None:
    dr = ImageDraw.Draw(target)
    c1 = (44, 49, 62, 255)
    c2 = (35, 39, 50, 255)
    for yy in range(0, h, cell):
        for xx in range(0, w, cell):
            col = c1 if ((xx // cell) + (yy // cell)) % 2 == 0 else c2
            dr.rectangle([x0 + xx, y0 + yy, min(x0 + w - 1, x0 + xx + cell - 1), min(y0 + h - 1, y0 + yy + cell - 1)], fill=col)
    dr.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], outline=(78, 86, 104, 255))


def build_preview(rendered: list[tuple[str, str, Image.Image]]) -> None:
    cols = 2
    rows = (len(rendered) + cols - 1) // cols
    card_w, card_h = 372, 360
    pad = 12
    header_h = 36
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 27, 34, 255))
    dr = ImageDraw.Draw(sheet)
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub = font_title

    dr.text(
        (pad, 10),
        "J05_B07 - Kamakura Coast, Kuromatsu Pine, Hydrangea, Tidepool & Jizo | 4x + 1x | fable-city.json",
        fill=(232, 236, 244, 255),
        font=font_title,
    )

    for idx, (name, desc, sp) in enumerate(rendered):
        r = idx // cols
        c = idx % cols
        cx = pad + c * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)
        dr.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=(30, 34, 43, 255), outline=(66, 72, 88, 255))

        dr.text((cx + 10, cy + 8), f"{idx + 1}. {name}", fill=(246, 204, 124, 255), font=font_title)
        dr.text((cx + 10, cy + 25), desc, fill=(176, 186, 202, 255), font=font_sub)

        # 1x corner thumbnail box
        tw, th = max(sp.width + 12, 44), max(sp.height + 12, 44)
        tx = cx + card_w - tw - 10
        ty = cy + 8
        draw_checkerboard(sheet, tx, ty, tw, th, cell=4)
        sheet.alpha_composite(sp, (tx + (tw - sp.width) // 2, ty + (th - sp.height) // 2))
        dr.text((tx, ty + th + 3), "1x", fill=(140, 150, 168, 255), font=font_sub)

        # 4x nearest-neighbor center preview
        sp4 = sp.resize((sp.width * 4, sp.height * 4), Image.Resampling.NEAREST)
        bw, bh = sp4.width + 24, sp4.height + 24
        avail_w = card_w - (tw + 26) if bh > 220 else card_w
        bx = cx + 10 + (avail_w - 20 - bw) // 2 if bh > 220 else cx + (card_w - bw) // 2
        by = cy + 54 + (card_h - 62 - bh) // 2
        draw_checkerboard(sheet, bx, by, bw, bh, cell=8)
        sheet.alpha_composite(sp4, (bx + 12, by + 12))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    rendered: list[tuple[str, str, Image.Image]] = []
    for name, desc, fn in SPECS:
        cv = fn()
        out = save_piece(cv, name)
        rendered.append((name, desc, cv.img))
        print(f"Wrote {out.name} ({cv.w}x{cv.h})")
    build_preview(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
