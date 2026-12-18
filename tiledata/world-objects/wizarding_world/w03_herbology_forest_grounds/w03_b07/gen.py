#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for W03 batch w03_b07.

Slug: w03_herbology_forest_grounds / Batch: w03_b07
Title: 숲지기 오두막·호박밭·장작·마법가마솥 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light; Class C flat decal)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_pumpkin(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    variant: str = "prize",
    stem_dir: int = 1,
) -> None:
    """Render a plump ribbed 3/4 top-down magical pumpkin with scalloped lobes & curly stem."""
    ora = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    mos = R["moss"]
    fol = R["foliage"]
    wod = R["wood"]

    if variant == "golden":
        ramp = [ora[0], ora[1], yel[2], ora[3], yel[4], yel[5]]
    elif variant == "unripe":
        ramp = [fol[0], mos[1], mos[2], mos[3], yel[3], yel[4]]
    elif variant == "deep":
        ramp = [red[0], red[1], ora[1], ora[2], ora[3], ora[4]]
    else:
        ramp = [ora[0], ora[1], ora[2], ora[3], ora[4], yel[4]]

    # 5 overlapping vertical lobes give scalloped top/bottom contour and natural rib grooves
    lobes = [
        (-0.66, 0.42, 0.86),
        (-0.34, 0.40, 0.96),
        (0.00, 0.42, 1.00),
        (0.34, 0.40, 0.96),
        (0.66, 0.42, 0.86),
    ]

    x_min = max(0, int(cx - rx - 2))
    x_max = min(c.w - 1, int(cx + rx + 2))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(c.h - 1, int(cy + ry + 2))

    mask: set[tuple[int, int]] = set()
    lobe_owner: dict[tuple[int, int], int] = {}

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            best_d = 9.9
            best_li = -1
            # Prefer front-center lobe (2), then mid lobes (1, 3), then outer lobes (0, 4)
            for li in (0, 4, 1, 3, 2):
                off_x, wr, hr = lobes[li]
                lcx = cx + off_x * rx
                lrx = max(1.2, wr * rx)
                lry = max(1.2, hr * ry)
                d = ((x - lcx) / lrx) ** 2 + ((y - cy) / lry) ** 2
                if d <= 1.0:
                    mask.add((x, y))
                    if li == 2 or best_li == -1 or (li in (1, 3) and best_li in (0, 4)):
                        best_li = li
                        best_d = d
            if best_li >= 0:
                lobe_owner[(x, y)] = best_li

    for x, y in mask:
        is_border = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        nx = (x - cx) / max(rx, 1.0)
        ny = (y - cy) / max(ry, 1.0)
        if is_border:
            # Soft dark-ramp material outline (slightly warmer on sunlit top-left edge)
            if nx < -0.2 and ny < -0.2:
                c.px(x, y, ramp[1])
            else:
                c.px(x, y, ramp[0])
            continue

        li = lobe_owner[(x, y)]
        off_x, wr, _ = lobes[li]
        local_x = (x - (cx + off_x * rx)) / max(1.0, wr * rx)

        # Rib crease between lobes
        is_rib = any(
            (x + dx, y) in lobe_owner and lobe_owner[(x + dx, y)] != li
            for dx in (-1,)
        )

        # Top-left directional lighting + 3/4 top-plane highlight
        light = -0.55 * nx - 0.65 * ny - 0.18 * abs(local_x)
        if is_rib and ny > -0.65:
            idx = 1 if nx > 0.1 or ny > 0.35 else 2
        elif light > 0.42:
            idx = 5
        elif light > 0.16:
            idx = 4
        elif light > -0.14:
            idx = 3
        elif light > -0.44:
            idx = 2
        else:
            idx = 1
        c.px(x, y, ramp[idx])

    # Recessed 3/4 calyx crown on upper top plane + thick curling woody-green stem
    sx = int(round(cx))
    sy = int(round(cy - ry * 0.52))
    c.px(sx - 1, sy, ramp[1])
    c.px(sx + 1, sy, ramp[1])
    c.px(sx, sy + 1, wod[2])
    c.px(sx, sy, mos[1])
    c.px(sx, sy - 1, mos[2])
    c.px(sx + stem_dir, sy - 1, mos[3])
    c.px(sx + stem_dir, sy - 2, mos[4])
    c.px(sx, sy - 2, fol[2])
    if rx >= 6.0:
        c.px(sx + 2 * stem_dir, sy - 3, mos[4])
        c.px(sx + stem_dir, sy - 3, mos[2])


def draw_vine_leaf(c: Canvas, cx: int, cy: int, big: bool = True) -> None:
    """Render a broad lobed pumpkin leaf in 3/4 view."""
    fol = R["foliage"]
    if big:
        pts = [
            (0, -2, fol[1]), (-1, -2, fol[1]), (1, -2, fol[1]),
            (-2, -1, fol[1]), (-1, -1, fol[4]), (0, -1, fol[5]), (1, -1, fol[3]), (2, -1, fol[1]),
            (-2, 0, fol[1]), (-1, 0, fol[4]), (0, 0, fol[4]), (1, 0, fol[3]), (2, 0, fol[1]),
            (-1, 1, fol[1]), (0, 1, fol[3]), (1, 1, fol[2]), (0, 2, fol[1]),
        ]
    else:
        pts = [
            (0, -1, fol[1]), (-1, -1, fol[3]),
            (-1, 0, fol[1]), (0, 0, fol[4]), (1, 0, fol[2]),
            (0, 1, fol[1]),
        ]
    for dx, dy, col in pts:
        c.px(cx + dx, cy + dy, col)


# ---------------------------------------------------------------------------
# 1. wz-w03-hut-pumpkin-p (3x2 = 48x32, Class B)
# Lush creeping pumpkin patch bearing oversized plump orange magical prize pumpkins.
# ---------------------------------------------------------------------------
def make_hut_pumpkin_p() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    soi = R["soil"]
    ear = R["earth"]
    fol = R["foliage"]
    mos = R["moss"]
    yel = R["yellow"]
    ora = R["orange"]

    # Organic dark garden soil mound & contact shadow footprint
    c.ellipse(24, 21, 21, 8.5, soi[1])
    c.ellipse(23, 20, 19, 7.2, soi[2])
    c.ellipse(22, 19, 15, 5.5, ear[1])
    for sx, sy, sc in [
        (7, 23, soi[3]), (12, 26, soi[0]), (18, 28, soi[0]), (26, 28, soi[0]),
        (35, 27, soi[0]), (41, 24, soi[0]), (14, 14, ear[2]), (30, 15, soi[3]),
    ]:
        c.px(sx, sy, sc)

    # Creeping pumpkin vines & curly tendrils spreading across patch
    vine_segs = [
        (3, 18, 12, 13), (12, 13, 24, 9), (24, 9, 39, 12), (39, 12, 45, 17),
        (5, 25, 16, 27), (26, 27, 42, 26), (16, 9, 10, 6), (31, 9, 37, 6),
    ]
    for x0, y0, x1, y1 in vine_segs:
        c.line(x0, y0, x1, y1, fol[2])
        c.line(x0, y0 - 1, x1, y1 - 1, fol[4])

    # Curly tendrils
    for tx, ty in [(4, 15), (5, 14), (10, 5), (11, 4), (38, 5), (39, 6), (45, 15), (46, 16), (29, 29), (30, 29)]:
        c.px(tx, ty, mos[4])

    # Broad rear & mid pumpkin leaves
    for lx, ly, big in [
        (8, 12, True), (15, 9, True), (23, 7, True), (39, 10, True),
        (43, 18, True), (5, 21, False), (33, 26, True), (15, 27, False),
    ]:
        draw_vine_leaf(c, lx, ly, big=big)

    # Back-right ripening green-gold gourd
    draw_pumpkin(c, cx=31.0, cy=10.5, rx=5.2, ry=4.2, variant="unripe", stem_dir=1)

    # Left plump deep-orange pumpkin
    c.shadow_ellipse(10.5, 25.5, 6.5, 3.0, soi[0])
    draw_pumpkin(c, cx=9.5, cy=21.0, rx=6.2, ry=5.2, variant="deep", stem_dir=-1)

    # Right golden-orange prize pumpkin
    c.shadow_ellipse(37.5, 25.5, 7.5, 3.5, soi[0])
    draw_pumpkin(c, cx=36.0, cy=20.0, rx=7.2, ry=6.0, variant="golden", stem_dir=1)

    # Foreground overlapping leaves
    draw_vine_leaf(c, 29, 25, big=False)
    draw_vine_leaf(c, 14, 26, big=False)

    # Center-front colossal magical prize pumpkin (hero focal point!)
    c.ellipse(23.5, 26.0, 9.5, 3.2, soi[0])
    draw_pumpkin(c, cx=22.0, cy=18.5, rx=9.4, ry=7.5, variant="prize", stem_dir=1)

    # Golden pumpkin blossoms tucked into foliage
    for bx, by in [(12, 11), (41, 13), (28, 26)]:
        c.px(bx, by, ora[3])
        c.px(bx - 1, by, yel[4])
        c.px(bx + 1, by, yel[4])
        c.px(bx, by - 1, yel[5])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w03-hut-woodpile (3x2 = 48x32, Class A)
# Neatly stacked split oak firewood under a small plank roof beside a chopping stump and axe.
# ---------------------------------------------------------------------------
def make_hut_woodpile() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    flw = R["floorwood"]
    cre = R["cream"]
    stl = R["steel"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadows
    c.rect(3, 28, 34, 30, asp[0])
    c.ellipse(41, 28, 6.0, 2.5, asp[0])

    # --- Left/Center: Covered Oak Firewood Rack (x=1..33, y=2..29) ---
    # Timber skid base & upright frame posts
    c.rect(2, 11, 32, 28, dkw[0])
    c.rect(3, 27, 31, 28, wod[2])
    c.hline(3, 31, 27, wod[4])
    # Left & right sturdy oak posts
    for px0 in (2, 30):
        c.rect(px0, 12, px0 + 2, 28, dkw[0])
        c.vline(px0 + 1, 12, 27, wod[4] if px0 == 2 else wod[3])
        c.vline(px0 + 2, 12, 27, wod[2])

    # Interior dark recess behind stacked logs
    c.rect(5, 12, 29, 26, dkw[1])

    # Tightly stacked split firewood end-grain rows (staggered half-rounds & wedges)
    wood_tones = [
        (ced[5], ced[6], wod[1]),
        (cre[4], cre[5], dkw[2]),
        (flw[4], flw[5], wod[2]),
        (ced[4], ced[5], dkw[1]),
    ]
    rows_y = [24, 21, 18, 15, 13]
    for r_idx, ry in enumerate(rows_y):
        x_cur = 5 + (r_idx % 2) * 2
        l_idx = r_idx * 3
        while x_cur + 3 <= 29:
            lw = 4 if (l_idx % 3 == 0 and x_cur + 4 <= 29) else 3
            mid, hi, bark = wood_tones[l_idx % len(wood_tones)]
            # Under-eave shadow darkens top row
            if ry <= 13:
                mid, hi = ced[2], ced[3]
            c.rect(x_cur, ry, x_cur + lw - 1, ry + 2, bark)
            c.rect(x_cur + 1, ry + 1, x_cur + lw - 1, ry + 2, mid)
            c.px(x_cur + 1, ry + 1, hi)
            if lw == 4:
                c.px(x_cur + 2, ry + 2, wod[3])  # heartwood pith check
            x_cur += lw
            l_idx += 1

    # Pitched 3/4 overlapping plank shed roof (x=1..33, y=2..12 -> 34% height!)
    c.rect(1, 2, 33, 11, dkw[0])
    courses = [
        (3, 4, wod[5], ced[5], wod[3]),
        (5, 6, wod[5], ced[4], wod[2]),
        (7, 8, wod[4], ced[4], wod[2]),
        (9, 10, wod[4], ced[5], wod[1]),
    ]
    for y0, y1, left_c, hi_c, seam_c in courses:
        c.hline(2, 32, y0, hi_c)
        c.hline(2, 32, y1, left_c)
        # Rightward subtle shading falloff
        c.hline(23, 32, y1, wod[3])
        c.hline(2, 32, y1, left_c if y1 < 9 else wod[3])
        # Plank joints
        for jx in (9 + (y0 % 3) * 2, 18 + (y0 % 2) * 3, 27):
            c.vline(jx, y0, y1, seam_c)
            c.px(jx + 1, y0, ced[6] if jx < 20 else ced[4])

    # Crisp front eave fascia & 1px cast shadow onto top logs
    c.hline(2, 24, 11, ced[5])
    c.hline(25, 32, 11, wod[3])
    c.hline(4, 30, 12, dkw[0])

    # Damp woodland moss tufts on plank roof
    for mx, my, mi in [
        (4, 3, 3), (5, 3, 4), (6, 4, 2), (26, 4, 2), (27, 4, 3), (28, 5, 4),
        (29, 5, 2), (28, 9, 2), (29, 9, 3), (30, 10, 2),
    ]:
        c.px(mx, my, mos[mi])

    # --- Right: Oak Chopping Block Stump & Embedded Splitting Axe (x=35..46, y=6..29) ---
    # Stump bark cylinder (x=35..45, y=18..28)
    c.rect(36, 19, 44, 27, dkw[0])
    # Flared root toes at base
    c.hline(35, 45, 27, dkw[1])
    c.hline(36, 44, 28, dkw[0])
    for sx in range(36, 45):
        if sx <= 38:
            col = wod[4]
        elif sx <= 41:
            col = wod[3]
        elif sx <= 43:
            col = wod[2]
        else:
            col = dkw[2]
        c.vline(sx, 20, 27, col)
    # Bark vertical furrows & moss fleck
    c.vline(39, 22, 27, wod[1])
    c.vline(42, 21, 27, dkw[1])
    c.px(36, 27, mos[3])
    c.px(37, 27, mos[2])

    # 3/4 elliptical pale heartwood cut top plane (cx=40, cy=19, rx=5, ry=2.4)
    c.ellipse(40, 19, 5.0, 2.4, wod[1])
    c.ellipse(40, 19, 4.1, 1.7, ced[5])
    c.hline(38, 42, 19, cre[5])
    c.px(40, 19, ced[3])  # growth ring center

    # Heavy forged iron splitting axe wedged into stump top (x=37..42, y=13..19)
    # Iron poll & flared blade bit
    for ax, ay, acol in [
        (38, 18, stl[2]), (39, 18, stl[5]), (40, 18, stl[6]),
        (37, 17, stl[1]), (38, 17, stl[4]), (39, 17, stl[5]), (40, 17, stl[6]),
        (37, 16, stl[1]), (38, 16, stl[3]), (39, 16, stl[4]), (40, 16, stl[5]), (41, 16, stl[2]),
        (38, 15, stl[1]), (39, 15, stl[3]), (40, 15, stl[4]), (41, 15, stl[2]),
        (39, 14, stl[2]), (40, 14, stl[3]),
    ]:
        c.px(ax, ay, acol)

    # Curved ash/hickory axe handle angling up-right (x=40..46, y=7..14)
    handle_pts = [
        (40, 13), (41, 12), (42, 11), (43, 10), (44, 9), (45, 8), (45, 7),
    ]
    for hx, hy in handle_pts:
        c.px(hx - 1, hy, wod[1])
        c.px(hx, hy, ced[5])
        c.px(hx + 1, hy, wod[3])
    c.px(45, 6, wod[1])
    c.px(46, 7, ced[6])  # swell knob at handle end

    # Freshly split log & woodchips on ground
    c.rect(33, 27, 36, 29, wod[1])
    c.hline(34, 35, 28, cre[4])
    c.px(45, 29, cre[5])
    c.px(38, 29, ced[5])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w03-hut-scarecrow (2x3 = 32x48, Class A)
# Straw-stuffed wooden scarecrow wearing a tattered black robe and pointed wizard hat.
# ---------------------------------------------------------------------------
def make_hut_scarecrow() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    nav = R["navy"]
    strw = R["straw"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]
    cre = R["cream"]
    soi = R["soil"]
    stn = R["stone"]
    asp = R["asphalt"]

    # Ground T-shaped drop shadow & earthen base mound
    c.ellipse(17, 44, 8.0, 2.5, asp[0])
    c.hline(8, 26, 45, asp[0])
    c.ellipse(15.5, 43.5, 5.5, 2.0, soi[1])
    c.hline(12, 19, 43, soi[3])
    # Bracing stones & base straw wisps at stake foot
    c.rect(11, 42, 13, 43, stn[3])
    c.px(12, 42, stn[5])
    c.rect(18, 42, 20, 44, stn[2])
    c.px(18, 42, stn[4])
    c.px(10, 44, strw[3])
    c.px(21, 44, strw[4])

    # Central vertical weathered timber stake (x=14..17, y=34..43)
    c.rect(14, 34, 17, 43, dkw[0])
    c.vline(15, 34, 42, wod[4])
    c.vline(16, 34, 42, wod[2])

    # Horizontal wooden cross-arm pole (x=1..30, y=21..23)
    c.rect(1, 21, 30, 23, dkw[0])
    c.hline(2, 29, 22, ced[4])
    c.hline(2, 15, 21, wod[3])
    c.px(2, 22, ced[5])
    c.px(29, 22, wod[3])

    # Bristling golden straw cuffs bursting out of both sleeves
    for sx, sy, si in [
        (3, 20, 4), (4, 19, 5), (5, 20, 3), (3, 23, 3), (4, 24, 4), (5, 25, 2), (2, 24, 5),
        (26, 20, 3), (27, 19, 4), (28, 20, 5), (26, 24, 4), (27, 25, 3), (28, 24, 2), (29, 24, 4),
    ]:
        c.px(sx, sy, strw[si])

    # Tattered dark wizard robe & wide draped sleeves (x=5..26, y=20..38)
    # Sleeves (x=5..10 and x=21..26, y=20..28)
    for x in range(5, 27):
        if 5 <= x <= 10:
            y_top, y_bot = 20, 26 + ((x - 5) % 3)
            c.vline(x, y_top, y_bot, ink[0])
            if 6 <= x <= 9:
                c.vline(x, y_top + 1, y_bot - 1, kur[3] if x <= 7 else kur[2])
        elif 21 <= x <= 26:
            y_top, y_bot = 20, 26 + ((26 - x) % 3)
            c.vline(x, y_top, y_bot, ink[0])
            if 22 <= x <= 25:
                c.vline(x, y_top + 1, y_bot - 1, kur[2] if x <= 23 else kur[1])

    # Main A-line wizard robe torso & tattered skirt (x=8..23, y=20..38)
    jagged_hem = [36, 38, 37, 35, 37, 38, 36, 38, 37, 35, 38, 37, 36, 37, 38, 35]
    for y in range(20, 39):
        half_w = 5 + (y - 20) // 4
        x0 = 15 - half_w
        x1 = 16 + half_w
        for x in range(x0, x1 + 1):
            hem_y = jagged_hem[(x - 8) % len(jagged_hem)]
            if y > hem_y:
                continue
            if x == x0 or x == x1 or y == hem_y:
                c.px(x, y, ink[0])
            else:
                # Pleated dark charcoal-indigo cloth with top-left light
                if x < 13:
                    col = kur[3] if (x + y // 4) % 3 != 0 else kur[2]
                elif x == 15:
                    col = ink[1]  # center robe placket seam
                elif x < 19:
                    col = kur[2] if x % 2 == 0 else nav[1]
                else:
                    col = kur[1]
                c.px(x, y, col)

    # Golden straw wisps peeking under jagged hem
    for sx, sy in [(11, 38), (12, 39), (18, 38), (19, 39), (14, 37)]:
        c.px(sx, sy, strw[4])

    # Stitched brown patchwork square on robe skirt
    c.rect(11, 31, 14, 34, cha[2])
    c.rect(12, 32, 13, 33, cha[4])
    for px_x, px_y in [(11, 31), (14, 31), (11, 34), (14, 34)]:
        c.px(px_x, px_y, cre[4])

    # Knotted hemp rope belt around waist (y=28..29)
    c.hline(10, 21, 28, strw[2])
    c.hline(10, 20, 29, strw[4])
    c.rect(16, 28, 17, 29, strw[5])  # knot
    c.vline(17, 30, 33, strw[3])
    c.px(18, 32, strw[4])

    # Straw neck ruff collar (y=19..21)
    for nx, ny, ni in [
        (10, 20, 4), (11, 19, 5), (12, 20, 3), (13, 21, 4), (15, 20, 5),
        (17, 21, 3), (18, 20, 4), (19, 19, 5), (20, 20, 3), (21, 20, 2),
    ]:
        c.px(nx, ny, strw[ni])

    # Plump stitched burlap sack head (x=11..20, y=13..19)
    c.ellipse(15.5, 16.5, 4.8, 3.6, wod[1])
    c.ellipse(15.5, 16.5, 3.9, 2.8, strw[3])
    c.ellipse(14.5, 15.8, 2.3, 1.6, strw[4])
    c.px(13, 15, strw[5])
    # Button/stitched eyes & crooked stitched smile
    c.px(13, 16, ink[0])
    c.px(18, 16, ink[0])
    c.hline(14, 17, 18, wod[2])
    c.px(13, 17, wod[2])
    c.px(15, 18, wod[1])
    c.px(17, 18, wod[1])

    # Wide tilted 3/4 pointed Wizard Hat (x=5..26, y=2..15)
    # Hat brim (3/4 oval tilted slightly, y=11..15)
    c.ellipse(15.5, 13.0, 10.2, 2.4, ink[0])
    c.ellipse(15.5, 12.6, 9.2, 1.7, kur[2])
    c.hline(8, 18, 12, kur[3])
    c.hline(9, 15, 11, kur[4])
    # Dark under-brim shadow casting across brow
    c.hline(11, 20, 14, ink[0])

    # Dusty leather & brass buckle hatband (x=10..21, y=10..11)
    c.hline(10, 21, 10, wod[2])
    c.hline(11, 20, 11, wod[3])
    c.rect(14, 10, 16, 11, yel[4])  # brass buckle
    c.px(15, 10, wod[1])

    # Crooked crumpled wizard cone bending whimsically to upper-right (y=2..9)
    cone_rows = [
        (9, 10, 21),
        (8, 11, 20),
        (7, 11, 20),
        (6, 12, 19),
        (5, 13, 19),
        (4, 14, 21),
        (3, 16, 23),
        (2, 19, 24),
    ]
    for cy, x0, x1 in cone_rows:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or cy == 2:
                c.px(x, cy, ink[0])
            elif x <= x0 + 2:
                c.px(x, cy, kur[4] if cy >= 5 else kur[3])
            elif x <= (x0 + x1) // 2:
                c.px(x, cy, kur[2])
            else:
                c.px(x, cy, kur[1])
    # Drooping tip curl at right (x=24..25, y=3..4)
    c.px(24, 3, ink[0])
    c.px(25, 4, ink[0])
    c.px(23, 3, kur[2])
    # Crumple crease & tiny stitched patch on wizard cone
    c.hline(13, 18, 7, ink[0])
    c.rect(16, 5, 18, 6, cha[3])
    c.px(16, 5, cha[5])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w03-hut-well (2x3 = 32x48, Class A)
# Round cobblestone farm well with timber shingle roof, windlass rope, and oak bucket.
# ---------------------------------------------------------------------------
def make_hut_well() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    pav = R["pavement"]
    flg = R["flagstone"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    gls = R["glass"]
    stl = R["steel"]
    strw = R["straw"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground drop shadow
    c.ellipse(17.0, 43.5, 12.5, 3.2, asp[0])

    # --- Round Cobblestone Well Curb (x=3..28, y=27..45) ---
    # Cylindrical stone masonry wall (curved bottom silhouette y=42..44)
    for y in range(31, 45):
        curve_inset = 0
        if y == 42:
            curve_inset = 1
        elif y == 43:
            curve_inset = 3
        elif y == 44:
            curve_inset = 6
        x0 = 3 + curve_inset
        x1 = 28 - curve_inset
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 44 or (y == 43 and (x <= x0 + 2 or x >= x1 - 2)):
                c.px(x, y, stn[0])
            else:
                # Cylindrical horizontal shading across round masonry
                t = (x - 3) / 25.0
                if t < 0.25:
                    base_i = 4
                elif t < 0.55:
                    base_i = 5
                elif t < 0.80:
                    base_i = 3
                else:
                    base_i = 2
                c.px(x, y, stn[base_i])

    # Horizontal & staggered vertical cobblestone mortar joints on cylinder
    for hy in (35, 39):
        c.hline(4, 27, hy, stn[1])
    for row_idx, (y0, y1, offset) in enumerate([(32, 34, 0), (36, 38, 3), (40, 42, 1)]):
        for jx in range(6 + offset, 27, 5):
            c.vline(jx, y0, y1, stn[1])
            if jx + 1 <= 26 and y0 + 1 <= 42:
                c.px(jx + 1, y0, stn[6] if jx < 17 else pav[4])
                if (jx + row_idx) % 2 == 0:
                    c.px(jx + 2, y0 + 1, flg[3] if jx < 18 else pav[2])

    # Lush damp moss patches clinging to cobblestones
    for mx, my, mi in [
        (5, 36, 3), (6, 35, 4), (7, 36, 2), (6, 41, 2), (7, 42, 3), (8, 42, 4),
        (14, 39, 3), (15, 40, 4), (16, 39, 2), (22, 35, 2), (23, 36, 3),
        (21, 42, 2), (22, 43, 3), (10, 44, 2),
    ]:
        c.px(mx, my, mos[mi])
    c.px(8, 43, fol[3])
    c.px(15, 43, fol[2])

    # 3/4 elliptical stone coping rim top plane (cx=15.5, cy=30.5, rx=12.5, ry=4.2)
    c.ellipse(15.5, 30.5, 12.5, 4.2, stn[0])
    c.ellipse(15.5, 30.5, 11.5, 3.4, stn[4])
    c.ellipse(14.8, 30.0, 10.5, 2.8, stn[5])
    # Coping stone radial joints
    for rx_j, ry_j in [(6, 29), (11, 27), (16, 27), (21, 27), (25, 29), (8, 33), (14, 34), (20, 33)]:
        c.px(rx_j, ry_j, stn[2])
        c.px(rx_j + 1, ry_j, stn[6])

    # Deep dark water shaft opening inside coping ring
    c.ellipse(15.5, 30.5, 8.2, 2.2, stn[0])
    c.ellipse(15.5, 30.7, 7.2, 1.6, gls[0])
    c.hline(11, 19, 31, gls[1])
    c.hline(12, 15, 31, gls[3])  # faint deep water reflection

    # --- Twin Timber Roof Posts, Windlass Drum, Crank & Oak Bucket ---
    for px0, light_post in [(4, True), (25, False)]:
        c.rect(px0, 14, px0 + 2, 30, dkw[0])
        c.vline(px0 + 1, 15, 29, wod[5] if light_post else wod[3])
        c.vline(px0 + 2, 15, 29, wod[3] if light_post else wod[2])

    # Horizontal wooden windlass axle (x=7..24, y=20..22)
    c.rect(7, 20, 24, 22, dkw[1])
    c.hline(7, 24, 20, ced[5])
    c.hline(7, 24, 21, wod[4])
    # Coiled hemp rope drum around center of axle (x=12..19, y=19..22)
    for rx in range(12, 20):
        c.vline(rx, 19, 22, strw[4] if rx % 2 == 0 else strw[2])
        c.px(rx, 19, strw[5] if rx % 2 == 0 else strw[3])

    # Wrought-iron hand crank on right post (x=28..30, y=19..24)
    c.hline(28, 29, 21, stl[3])
    c.vline(29, 21, 24, stl[2])
    c.hline(29, 30, 24, stl[4])

    # Hanging taut rope & small iron-hooped oak water bucket (x=13..18, y=23..30)
    c.vline(15, 23, 25, strw[4])
    c.vline(16, 23, 25, strw[2])
    # Bucket bail & body
    c.frame(13, 25, 18, 26, stl[3])
    c.rect(13, 26, 18, 30, dkw[0])
    c.rect(14, 27, 17, 29, wod[4])
    c.vline(14, 27, 29, ced[5])
    c.hline(13, 18, 28, stl[3])  # iron hoop
    c.hline(14, 17, 26, gls[5])  # brimming clear well water in bucket

    # --- Pitched 3/4 Mossy Timber Shingle Roof (x=1..30, y=2..16 -> 31% height!) ---
    # Ridge beam at y=2..3, flaring slightly to wide front eave at y=14..15
    for y in range(2, 16):
        inset = max(0, (8 - y) // 2)
        x0 = 1 + inset
        x1 = 30 - inset
        c.hline(x0, x1, y, dkw[0])

    # Ridge cap (y=3..4)
    c.hline(5, 26, 3, ced[5])
    c.hline(4, 27, 4, wod[3])

    # 4 overlapping scalloped shingle courses (y=5..14)
    shingle_rows = [(5, 6, 0), (7, 9, 2), (10, 12, 1), (13, 14, 3)]
    for y0, y1, off in shingle_rows:
        inset = max(0, (8 - y0) // 2) + 1
        sx0, sx1 = 1 + inset, 30 - inset
        for y in range(y0, y1 + 1):
            for x in range(sx0, sx1 + 1):
                col = ced[4] if x < 14 else (wod[4] if x < 22 else wod[3])
                if y == y0:
                    col = ced[5] if x < 16 else wod[4]
                c.px(x, y, col)
        # Vertical shingle slots & bottom course shadow line
        for jx in range(sx0 + off, sx1, 4):
            c.vline(jx, y0, y1, wod[1])
            if jx + 1 <= sx1:
                c.px(jx + 1, y0, ced[6] if jx < 15 else ced[4])
        c.hline(sx0, sx1, y1, dkw[2] if y1 < 14 else ced[4])

    # Under-eave deep shadow across posts (y=15..16)
    c.hline(2, 29, 15, dkw[0])
    c.hline(4, 27, 16, dkw[1])

    # Moss clumps perched on damp wooden shingles
    for mx, my, mi in [
        (6, 5, 3), (7, 5, 4), (8, 6, 3), (9, 6, 2),
        (21, 7, 2), (22, 7, 4), (23, 8, 3), (24, 8, 2),
        (4, 12, 3), (5, 13, 4), (6, 13, 2), (25, 13, 3), (26, 13, 2),
    ]:
        c.px(mx, my, mos[mi])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w03-hut-doghouse (2x2 = 32x32, Class A)
# Sturdy plank kennel with pitched dark-wood roof, straw bedding, and iron water bowl.
# ---------------------------------------------------------------------------
def make_hut_doghouse() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    strw = R["straw"]
    stl = R["steel"]
    gls = R["glass"]
    cre = R["cream"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadow under kennel & bowl
    c.rect(3, 27, 24, 29, asp[0])
    c.ellipse(27, 28, 4.0, 2.0, asp[0])

    # --- Kennel Front Timber Wall (x=3..22, y=8..27) ---
    for y in range(8, 28):
        # Upper gable triangle tapers above y=14
        if y < 14:
            half = 2 + int((y - 8) * 1.4)
            x0, x1 = 12 - half, 13 + half
        else:
            x0, x1 = 3, 22
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 27:
                c.px(x, y, dkw[0])
            else:
                if (y - 10) % 3 == 0:
                    c.px(x, y, wod[1])  # horizontal plank seam
                else:
                    c.px(x, y, wod[4] if x < 12 else (wod[3] if x < 18 else wod[2]))
    # Heavy corner timber trim posts
    c.vline(4, 14, 26, ced[4])
    c.vline(21, 14, 26, wod[1])

    # --- True 3/4 Pitched Dark-Wood Plank Roof (y=2..15 -> 40% visible top plane!) ---
    # Ridge runs front-to-back from rear peak (12..13, 2) to front gable peak (12..13, 7).
    # Left slope faces top-left sunlight; right slope faces cool shade.
    for ry_off in range(0, 8):  # slope drop from ridge (0..7)
        # Rear-to-front depth runs 6px (dy = 0..5)
        for dy in range(0, 6):
            y = 2 + dy + ry_off
            lx = 12 - int(round(ry_off * 1.55))
            rx = 13 + int(round(ry_off * 1.55))
            if lx >= 1:
                if ry_off == 7 or dy == 0:
                    col_l = dkw[0]
                elif dy == 5:
                    col_l = ced[5]  # front gable bargeboard trim!
                elif ry_off % 2 == 0:
                    col_l = dkw[5]
                else:
                    col_l = dkw[4]
                c.px(lx, y, col_l)
                if lx + 1 <= 12 and dy < 5:
                    c.px(lx + 1, y, dkw[5] if ry_off % 2 == 0 else dkw[3])
            if rx <= 24:
                if ry_off == 7 or dy == 0:
                    col_r = dkw[0]
                elif dy == 5:
                    col_r = ced[3]  # shaded right bargeboard trim
                elif ry_off % 2 == 0:
                    col_r = dkw[3]
                else:
                    col_r = dkw[2]
                c.px(rx, y, col_r)
                if rx - 1 >= 13 and dy < 5:
                    c.px(rx - 1, y, dkw[2] if ry_off % 2 == 0 else dkw[1])

    # Ridge cap timber beam (x=12..13, y=2..7)
    c.vline(12, 2, 7, ced[5])
    c.vline(13, 2, 7, wod[3])
    c.px(12, 2, dkw[1])
    c.px(13, 2, dkw[1])
    # Iron corner bracket on roof & small moss tuft on shaded slope
    c.px(12, 7, stl[4])
    c.px(13, 7, stl[3])
    for mx, my, mi in [(18, 7, 3), (19, 8, 4), (20, 8, 2)]:
        c.px(mx, my, mos[mi])

    # Small wooden nameplate plaque above arched doorway ("FANG")
    c.rect(10, 12, 15, 14, wod[1])
    c.hline(11, 14, 13, ced[5])

    # Arched hound entrance doorway (x=8..17, y=16..27)
    for y in range(16, 28):
        for x in range(8, 18):
            if y == 16 and (x <= 9 or x >= 16):
                continue
            if y == 17 and (x == 8 or x == 17):
                c.px(x, y, ced[4])
                continue
            if x == 8 or x == 17 or (y == 16 and 10 <= x <= 15):
                c.px(x, y, ced[4] if x <= 13 else wod[3])
            else:
                c.px(x, y, dkw[0] if y < 23 else dkw[1])

    # Golden straw bedding spilling warmly out of kennel doorway (x=7..19, y=24..29)
    straw_pts = [
        (9, 25, 3), (10, 24, 4), (11, 25, 5), (12, 25, 3), (13, 24, 4), (14, 25, 5), (15, 25, 3), (16, 25, 2),
        (8, 26, 3), (9, 26, 4), (10, 26, 5), (11, 26, 4), (12, 26, 5), (13, 26, 3), (14, 26, 4), (15, 26, 3), (16, 26, 4),
        (7, 27, 2), (8, 27, 4), (9, 27, 5), (10, 27, 3), (11, 27, 4), (12, 27, 5), (13, 27, 4), (14, 27, 5), (15, 27, 3), (17, 27, 4),
        (8, 28, 3), (10, 28, 4), (11, 28, 5), (13, 28, 3), (15, 28, 4), (16, 28, 2), (18, 28, 3),
        (11, 29, 3), (14, 29, 4),
    ]
    for sx, sy, si in straw_pts:
        c.px(sx, sy, strw[si])

    # Chew bone beside bedding (x=19..22, y=28..29)
    c.hline(19, 22, 28, cre[5])
    c.px(19, 29, cre[4])
    c.px(22, 29, cre[3])

    # Heavy cast-iron hound water bowl on front-right (x=23..30, y=23..28)
    c.ellipse(26.5, 26.0, 3.8, 2.3, stl[0])
    c.ellipse(26.5, 25.5, 3.6, 2.0, stl[2])
    c.ellipse(26.5, 24.8, 3.3, 1.5, stl[4])
    c.ellipse(26.5, 24.8, 2.4, 1.0, gls[4])
    c.px(25, 24, gls[6])  # bright water glint
    c.px(24, 26, stl[4])  # metallic highlight on bowl wall

    return c


# ---------------------------------------------------------------------------
# 6. wz-w03-hut-cauldron (2x2 = 32x32, Class A)
# Heavy iron stew kettle hung on a wooden tripod over a crackling stone campfire.
# ---------------------------------------------------------------------------
def make_hut_cauldron() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    asp = R["asphalt"]
    stn = R["stone"]
    pav = R["pavement"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    ora = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    strw = R["straw"]
    fol = R["foliage"]
    cwh = R["coolwhite"]
    cre = R["cream"]

    # Ground contact shadows under campfire ring & tripod feet
    c.ellipse(16, 27, 11.0, 3.5, asp[0])
    c.px(3, 29, asp[0])
    c.px(28, 29, asp[0])

    # Rear center wooden tripod leg (behind kettle & fire, x=15..16, y=4..22)
    c.vline(15, 4, 22, dkw[2])
    c.vline(16, 4, 22, dkw[1])

    # --- Stone Campfire Ring & Crackling Fire (x=6..25, y=21..29) ---
    # Rear stones
    for sx, sy in [(8, 22), (11, 21), (20, 21), (23, 22)]:
        c.rect(sx, sy, sx + 2, sy + 1, stn[2])
        c.px(sx, sy, stn[4])

    # Charred crossed firewood logs in pit
    c.line(8, 26, 22, 23, dkw[2])
    c.line(9, 23, 23, 26, dkw[1])
    c.hline(10, 21, 25, red[2])  # glowing ember bed

    # Crackling campfire flames licking upward beneath cauldron
    flame_pts = [
        (11, 24, red[3]), (12, 23, ora[3]), (12, 24, ora[4]), (13, 22, ora[4]), (13, 23, yel[4]), (13, 24, yel[5]),
        (14, 23, ora[4]), (14, 24, yel[4]), (15, 22, ora[4]), (15, 23, yel[5]), (15, 24, yel[5]),
        (16, 21, ora[3]), (16, 22, yel[4]), (16, 23, yel[5]), (16, 24, yel[4]),
        (17, 23, ora[4]), (17, 24, yel[4]), (18, 22, ora[3]), (18, 23, ora[4]), (18, 24, ora[3]),
        (19, 23, red[3]), (19, 24, ora[3]), (20, 24, red[2]),
    ]
    for fx, fy, fcol in flame_pts:
        c.px(fx, fy, fcol)

    # Front ring of rounded fieldstones (warmly lit on inner top edges)
    front_stones = [(6, 24, 3), (9, 26, 3), (13, 27, 3), (17, 27, 3), (21, 26, 3), (23, 24, 3)]
    for sx, sy, sw in front_stones:
        c.rect(sx, sy, sx + sw - 1, sy + 2, stn[0])
        c.rect(sx + 1, sy + 1, sx + sw - 1, sy + 1, stn[3] if sx < 18 else pav[2])
        c.px(sx + 1, sy, ora[3] if 9 <= sx <= 20 else stn[5])

    # --- Heavy Pot-Bellied Cast-Iron Stew Cauldron (x=8..23, y=11..22) ---
    # Spherical cast-iron belly
    cx, cy, rx, ry = 15.5, 17.0, 7.2, 5.2
    for y in range(12, 23):
        for x in range(8, 24):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.78:
                    # Warm firelight underglow along bottom rim
                    if dy > 0.55 and abs(dx) < 0.65:
                        c.px(x, y, red[1])
                    else:
                        c.px(x, y, stl[0])
                elif dy > 0.52:
                    c.px(x, y, ora[2] if abs(dx) < 0.45 else red[1])
                elif dx < -0.25 and dy < 0.15:
                    c.px(x, y, stl[4] if (dx > -0.55 and dy < -0.1) else stl[3])
                elif dx < 0.25:
                    c.px(x, y, stl[2])
                else:
                    c.px(x, y, stl[1])
    # Specular metallic gleam on upper-left iron belly + side lug ears
    c.px(11, 16, stl[5])
    c.px(12, 16, stl[4])
    c.px(8, 14, stl[2])
    c.px(23, 14, stl[1])

    # Flared 3/4 elliptical cauldron mouth & simmering magical golden stew
    c.ellipse(15.5, 13.0, 6.6, 2.4, stl[0])
    c.ellipse(15.5, 13.0, 5.8, 1.8, stl[3])
    c.hline(11, 17, 11, stl[4])
    # Simmering stew inside mouth
    c.ellipse(15.5, 13.2, 4.8, 1.3, ora[3])
    c.hline(12, 18, 13, ora[4])
    c.px(14, 13, yel[5])  # stew bubble
    c.px(17, 13, cre[6])  # popping bubble highlight
    c.px(15, 13, fol[4])  # floating herb leaf
    c.px(13, 14, yel[4])

    # Arched iron bail handle & hanging chain from tripod apex
    c.hline(12, 19, 9, stl[3])
    c.px(11, 10, stl[4])
    c.px(10, 11, stl[3])
    c.px(10, 12, stl[2])
    c.px(20, 10, stl[2])
    c.px(21, 11, stl[2])
    c.px(21, 12, stl[1])
    # Iron suspension chain (x=15..16, y=6..9)
    for cy_ch in range(6, 10):
        c.px(15 + (cy_ch % 2), cy_ch, stl[5])
        c.px(16 - (cy_ch % 2), cy_ch, stl[2])

    # Delicate steam wisps rising above simmering stew
    c.px(12, 10, cwh[4])
    c.px(11, 8, cwh[5])
    c.px(19, 10, cwh[4])
    c.px(20, 8, cwh[3])

    # --- Front-Left & Front-Right Lashed Timber Tripod Poles ---
    for step in range(0, 26):
        y = 3 + step
        lx = int(round(14.5 - step * 0.46))
        rx_p = int(round(16.5 + step * 0.46))
        # Left pole (top-left lit)
        c.px(lx - 1, y, dkw[0])
        c.px(lx, y, ced[4] if step < 18 else wod[4])
        c.px(lx + 1, y, wod[2])
        # Right pole
        c.px(rx_p - 1, y, wod[1])
        c.px(rx_p, y, wod[3])
        c.px(rx_p + 1, y, dkw[0])

    # Hemp rope lashing knot at tripod apex (x=13..18, y=3..5)
    c.rect(13, 3, 18, 5, wod[1])
    c.hline(13, 18, 4, strw[4])
    c.hline(14, 17, 3, strw[5])
    c.hline(14, 17, 5, strw[3])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w03-hut-wheelbar (2x2 = 32x32, Class A)
# Weathered timber garden wheelbarrow loaded with orange pumpkins and a hand trowel.
# ---------------------------------------------------------------------------
def make_hut_wheelbar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    soi = R["soil"]
    stl = R["steel"]
    strw = R["straw"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(18, 27.5, 11.5, 2.8, asp[0])

    # Rear wooden handle & rear V-leg (3/4 depth offset higher/back)
    c.line(3, 13, 10, 14, wod[3])
    c.line(3, 14, 10, 15, dkw[1])
    c.line(12, 20, 13, 26, dkw[2])
    c.line(15, 20, 13, 26, dkw[1])

    # --- Right Spoked Iron-Rimmed Wooden Wheel (cx=26, cy=22, rx=4, ry=4.5) ---
    c.ellipse(26, 22, 4.2, 4.6, stl[1])
    c.ellipse(26, 22, 3.3, 3.7, wod[4])
    c.ellipse(26, 22, 2.2, 2.5, asp[0])
    # Clear transparent gaps between spokes, then draw crisp oak spokes & iron tire sheen
    for y in range(20, 25):
        for x in range(24, 29):
            if (x - 26) ** 2 + (y - 22) ** 2 <= 4:
                c.px(x, y, None)
    c.hline(23, 29, 22, wod[4])
    c.vline(26, 19, 25, wod[4])
    c.line(24, 20, 28, 24, wod[3])
    c.line(24, 24, 28, 20, wod[3])
    # Top-left steel tire highlight & iron hub
    c.px(24, 18, stl[4])
    c.px(25, 18, stl[5])
    c.px(23, 19, stl[4])
    c.rect(25, 21, 26, 22, stl[5])
    # Wheel axle struts projecting from tray
    c.line(21, 20, 26, 21, dkw[1])
    c.line(21, 21, 26, 22, ced[4])

    # --- Open 3/4 Wooden Tray Back Rim & Soil Bed (x=8..24, y=10..16) ---
    c.rect(9, 10, 23, 15, dkw[0])
    c.hline(10, 22, 10, ced[4])
    c.ellipse(16, 13, 6.5, 2.6, soi[2])
    c.ellipse(15.5, 13, 5.2, 1.8, soi[3])
    # Straw wisps in tray bed
    c.px(10, 13, strw[4])
    c.px(22, 13, strw[3])

    # --- Loaded Cargo: Two Plump Orange Pumpkins, Vine Leaf & Garden Trowel ---
    # Trailing green vine leaf hanging over rear-right rim
    draw_vine_leaf(c, 22, 11, big=False)
    # Right golden pumpkin in tray
    draw_pumpkin(c, cx=19.5, cy=11.0, rx=3.8, ry=3.4, variant="golden", stem_dir=1)
    # Left larger prize orange pumpkin in tray
    draw_pumpkin(c, cx=14.0, cy=10.2, rx=4.6, ry=4.0, variant="prize", stem_dir=-1)

    # Hand garden trowel stuck upright-left into potting soil (x=8..11, y=5..12)
    # Polished steel scoop entering soil
    c.px(10, 12, stl[3])
    c.px(10, 11, stl[5])
    c.px(11, 11, stl[3])
    c.px(9, 10, stl[6])
    c.px(10, 10, stl[4])
    # Wooden trowel handle grip at top-left
    c.px(9, 9, stl[2])
    c.px(8, 8, ced[5])
    c.px(9, 8, wod[2])
    c.px(7, 7, ced[6])
    c.px(8, 7, wod[3])
    c.px(7, 6, wod[1])

    # --- Front Slatted Timber Tray Side Panel (trapezoidal 3/4 body, x=8..24, y=14..22) ---
    for y in range(14, 23):
        x0 = 8 + (y - 14) // 3
        x1 = 24 - (y - 14) // 4
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 22:
                c.px(x, y, dkw[0])
            elif y == 14:
                c.px(x, y, ced[5] if x < 18 else ced[4])  # sunlit front tray rim!
            elif y == 18:
                c.px(x, y, wod[1])  # horizontal plank seam
            else:
                c.px(x, y, wod[4] if x < 16 else (wod[3] if x < 20 else wod[2]))

    # Wrought-iron corner brackets on wooden tray
    c.vline(10, 15, 21, stl[3])
    c.vline(21, 15, 21, stl[2])
    c.px(10, 16, stl[5])
    c.px(21, 16, stl[4])
    # Trailing pumpkin tendril over front rim
    c.px(16, 14, fol[4])
    c.px(16, 15, fol[5])
    c.px(17, 16, fol[3])

    # Front wooden grip handle (x=1..9, y=16..18) & front V-leg (x=10..14, y=22..28)
    c.line(1, 16, 9, 17, dkw[0])
    c.line(1, 17, 9, 18, ced[5])
    c.line(2, 18, 9, 19, wod[2])
    # Sturdy front wooden support leg
    c.line(10, 22, 11, 28, dkw[0])
    c.line(11, 22, 12, 28, wod[4])
    c.line(15, 22, 12, 28, wod[2])
    c.hline(11, 13, 25, stl[2])  # iron leg tie-bar

    return c


# ---------------------------------------------------------------------------
# 8. wz-w03-hut-washline (3x2 = 48x32, Class A)
# Twin wooden posts strung with rope drying oversized patched cloaks and blankets.
# ---------------------------------------------------------------------------
def make_hut_washline() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    strw = R["straw"]
    nav = R["navy"]
    kur = R["kuro"]
    ink = R["ink"]
    mpl = R["maple"]
    ora = R["orange"]
    cre = R["cream"]
    cha = R["cha"]
    stn = R["stone"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadows under posts + soft cast shadow ribbon under laundry
    c.ellipse(5.5, 28.5, 4.0, 1.8, asp[0])
    c.ellipse(42.5, 28.5, 4.0, 1.8, asp[0])
    c.hline(9, 20, 29, asp[0])
    c.hline(22, 32, 29, asp[0])
    c.hline(34, 40, 28, asp[0])

    # --- Twin Notched Timber Clothesline Posts (x=4..6 and x=41..43, y=3..28) ---
    for px0, brace_dir in [(4, 1), (41, -1)]:
        # Diagonal base wooden strut
        bx = px0 + (2 if brace_dir == 1 else 0)
        c.line(bx, 23, bx + 3 * brace_dir, 28, dkw[1])
        c.line(bx, 24, bx + 2 * brace_dir, 28, wod[3])
        # Upright oak post
        c.rect(px0, 3, px0 + 2, 28, dkw[0])
        c.vline(px0 + 1, 4, 27, ced[4] if px0 == 4 else wod[4])
        c.vline(px0 + 2, 4, 27, wod[3] if px0 == 4 else wod[2])
        c.hline(px0, px0 + 2, 3, ced[5])  # 3/4 post top face
        # Cross-peg & coiled rope wrap
        c.hline(px0 - 1, px0 + 3, 5, wod[2])
        c.hline(px0, px0 + 2, 6, strw[4])
        c.hline(px0, px0 + 2, 7, strw[2])
        # Stone & moss footing
        c.px(px0 - 1, 27, stn[3])
        c.px(px0 + 3, 27, mos[3])
        c.px(px0 + 1, 28, mos[2])

    # Sagging catenary hemp clothesline rope across x=7..40
    def rope_y(x: int) -> int:
        t = (x - 23.5) / 17.5
        return int(round(7.4 - 1.5 * (t * t)))

    for x in range(7, 41):
        ry = rope_y(x)
        c.px(x, ry, strw[4])
        c.px(x, ry + 1, strw[1])

    # --- Garment 1 (Left, x=9..19, y=6..25): Oversized Patched Dark Wizard Cloak ---
    hem_1 = [24, 25, 24, 23, 25, 25, 24, 25, 23, 24, 23]
    for x in range(9, 20):
        ry = rope_y(x)
        yb = hem_1[x - 9]
        for y in range(ry, yb + 1):
            if x == 9 or x == 19 or y == yb:
                c.px(x, y, ink[0])
            elif y == ry:
                c.px(x, y, nav[4] if x < 16 else nav[3])  # 3/4 rounded shoulder fold over rope!
            elif y == ry + 1:
                c.px(x, y, nav[3])
            else:
                # Vertical cloak pleats & draped hood fold
                if x in (12, 16):
                    c.px(x, y, kur[1])
                elif x < 14:
                    c.px(x, y, nav[2] if (x + y // 5) % 2 == 0 else kur[2])
                else:
                    c.px(x, y, nav[1])
    # Draped wizard hood contour on upper cloak back (x=11..15, y=8..13)
    c.hline(12, 14, 13, ink[0])
    c.vline(11, 9, 12, nav[3])
    c.vline(15, 9, 12, ink[1])
    # Stitched brown patchwork repair on lower cloak
    c.rect(14, 17, 17, 20, cha[2])
    c.rect(15, 18, 16, 19, cha[4])
    c.px(14, 17, cre[4])
    c.px(17, 20, cre[4])

    # --- Garment 2 (Center, x=21..31, y=7..24): Plaid Wool Cottage Blanket ---
    for x in range(21, 32):
        ry = rope_y(x)
        for y in range(ry, 24):
            if x == 21 or x == 31 or y == 23:
                c.px(x, y, mpl[0])
            elif y == ry:
                # Plump 3/4 folded wool top roll catching top-left sun
                c.px(x, y, cre[5] if x in (24, 28) else mpl[5])
            elif y == ry + 1:
                c.px(x, y, cre[4] if x in (24, 28) else mpl[4])
            else:
                # Warm tartan plaid check weave (crimson maple + golden orange + cream stripe)
                is_h_stripe = y in (12, 17, 21)
                is_v_stripe = x in (24, 28)
                if is_h_stripe and is_v_stripe:
                    col = cre[5]
                elif is_h_stripe:
                    col = ora[4] if x < 28 else ora[3]
                elif is_v_stripe:
                    col = cre[3]
                else:
                    col = mpl[3] if x < 27 else mpl[2]
                c.px(x, y, col)
    # Knotted cream wool fringe tassels along bottom hem (y=24)
    for fx in range(22, 31, 2):
        c.px(fx, 24, cre[4])
        c.px(fx + 1, 24, mpl[1])

    # --- Garment 3 (Right, x=33..39, y=6..21): Gamekeeper's Moleskin Work Vest/Apron ---
    for x in range(33, 40):
        ry = rope_y(x)
        yb = 21 if 34 <= x <= 38 else 20
        for y in range(ry, yb + 1):
            if x == 33 or x == 39 or y == yb:
                c.px(x, y, wod[1])
            elif y == ry:
                c.px(x, y, strw[5])  # sunlit folded top ridge
            else:
                c.px(x, y, strw[3] if x < 37 else strw[2])
    # Apron pocket & leather patch detail
    c.frame(35, 14, 37, 17, ced[2])
    c.px(36, 15, ced[4])

    # Crisp wooden clothespins pinching garments onto the line
    for pin_x in (10, 18, 22, 30, 34, 38):
        py = rope_y(pin_x)
        c.px(pin_x, py - 1, ced[6])
        c.px(pin_x, py, ced[4])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w03-hut-stone-wl (4x2 = 64x32, Class A)
# Rustic dry-stacked grey fieldstone garden wall dotted with moss tufts.
# ---------------------------------------------------------------------------
def make_hut_stone_wl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stn = R["stone"]
    pav = R["pavement"]
    flg = R["flagstone"]
    mos = R["moss"]
    fol = R["foliage"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # Bottom-right ground drop shadow
    c.rect(3, 28, 62, 30, asp[0])
    c.hline(5, 61, 31, asp[1])

    # Irregular coping capstones along top 3/4 plane (x0, x1, y_top, y_front, ramp)
    capstones = [
        (1, 7, 5, 13, stn),    # left rounded cheek pillar stone
        (8, 13, 6, 13, pav),
        (14, 18, 7, 13, flg),
        (19, 25, 6, 12, stn),
        (26, 30, 6, 13, pav),
        (31, 37, 5, 13, stn),
        (38, 42, 7, 13, flg),
        (43, 48, 6, 12, pav),
        (49, 54, 6, 13, stn),
        (55, 61, 5, 13, pav),  # right rounded cheek pillar stone
    ]

    # Fill dry-stone dark crevice backing body (x=1..61, y=7..28)
    c.rect(1, 7, 61, 28, stn[0])

    # Render 3/4 top coping capstones (visible top plane y=5..13 -> ~35% of wall height!)
    for x0, x1, yt, yf, rmp in capstones:
        hi_i = min(len(rmp) - 1, 6)
        top_i = min(len(rmp) - 1, 5)
        mid_i = min(len(rmp) - 1, 4)
        sh_i = 2
        for y in range(yt, yf + 1):
            for x in range(x0, x1 + 1):
                # Rounded stone corners
                if (y == yt or y == yf) and (x == x0 or x == x1):
                    c.px(x, y, stn[0])
                elif y == yt or x == x0:
                    c.px(x, y, rmp[1])
                elif x == x1 or y == yf:
                    c.px(x, y, stn[0])
                elif y == yf - 1:
                    c.px(x, y, rmp[hi_i])  # crisp sunlit front lip of 3/4 top stone!
                elif y == yt + 1:
                    c.px(x, y, rmp[mid_i])
                else:
                    c.px(x, y, rmp[top_i] if x < x1 - 1 else rmp[sh_i])
        # Under-coping overhang shadow row
        c.hline(x0, x1, yf + 1, stn[0])

    # Helper to draw individual rounded dry-stacked boulder on front elevation
    def draw_boulder(bx0: int, by0: int, bx1: int, by1: int, rmp: list[RGBA]) -> None:
        top_c = rmp[min(len(rmp) - 1, 5)]
        mid_c = rmp[min(len(rmp) - 1, 3)]
        low_c = rmp[2]
        drk_c = rmp[1]
        for y in range(by0, by1 + 1):
            for x in range(bx0, bx1 + 1):
                if (x in (bx0, bx1)) and (y in (by0, by1)):
                    c.px(x, y, stn[0])
                elif x == bx1 or y == by1:
                    c.px(x, y, drk_c)
                elif y == by0:
                    c.px(x, y, top_c if x < bx1 - 1 else mid_c)
                elif x == bx0:
                    c.px(x, y, mid_c)
                else:
                    c.px(x, y, mid_c if (x + y) % 4 != 0 else low_c)

    # 3 interlocking dry-stacked courses of irregular fieldstones (y=14..28)
    course_1 = [
        (1, 14, 7, 18, pav), (8, 14, 15, 18, stn), (16, 14, 21, 17, flg),
        (22, 13, 29, 18, pav), (30, 14, 35, 18, stn), (36, 14, 43, 18, flg),
        (44, 13, 50, 17, stn), (51, 14, 55, 18, pav), (56, 14, 61, 18, stn),
    ]
    course_2 = [
        (1, 19, 5, 23, stn), (6, 19, 12, 23, flg), (13, 19, 20, 23, pav),
        (21, 18, 26, 22, stn), (27, 19, 34, 23, pav), (35, 19, 40, 23, stn),
        (41, 19, 47, 22, pav), (48, 18, 54, 23, flg), (55, 19, 61, 23, pav),
    ]
    course_3 = [
        (1, 24, 8, 28, pav), (9, 24, 16, 28, stn), (17, 24, 23, 28, flg),
        (24, 23, 31, 28, stn), (32, 24, 38, 28, pav), (39, 24, 45, 28, flg),
        (46, 23, 53, 28, stn), (54, 24, 61, 28, stn),
    ]
    for b in course_1 + course_2 + course_3:
        draw_boulder(*b)

    # Small chinking stones wedged into dry crevices
    for cx_p, cy_p in [(16, 18), (22, 23), (35, 18), (45, 18), (47, 23)]:
        c.px(cx_p, cy_p, stn[4])

    # Lush emerald & olive moss tufts atop coping joints, crevices & base
    moss_spots = [
        # Top coping moss cushions
        (13, 7, 3), (14, 7, 4), (14, 8, 5), (15, 8, 3), (13, 12, 2),
        (37, 6, 3), (38, 7, 4), (38, 8, 5), (39, 8, 3), (37, 9, 2),
        (54, 6, 3), (55, 7, 4), (54, 7, 2),
        # Crevice & base moss tufts
        (7, 18, 3), (8, 19, 4), (8, 20, 2),
        (25, 18, 2), (26, 18, 4), (27, 19, 3),
        (4, 27, 3), (5, 26, 4), (6, 27, 2),
        (18, 27, 2), (19, 26, 4), (20, 27, 5), (21, 27, 3),
        (33, 27, 3), (34, 26, 4), (35, 27, 2),
        (49, 27, 3), (50, 26, 5), (51, 27, 4), (52, 27, 2),
    ]
    for mx, my, mi in moss_spots:
        c.px(mx, my, mos[mi])

    # Tiny woodland weeds & wildflower specks at wall base
    for wx in (19, 34, 50):
        c.px(wx, 28, fol[3])
    c.px(20, 25, yel[4])
    c.px(50, 25, yel[5])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w03-hut-straw-dc (2x2 = 32x32, Class C, decal=true)
# Walkable farmyard decal of scattered golden straw wisps and autumn leaves.
# ---------------------------------------------------------------------------
def make_hut_straw_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    strw = R["straw"]
    cre = R["cream"]
    soi = R["soil"]
    wod = R["wood"]
    ora = R["orange"]
    mpl = R["maple"]
    yel = R["yellow"]
    rft = R["rooftile"]

    # Helper for crisp flat straw stalks lying flush on ground (1px contact edge + golden stalk)
    straw_stalks = [
        (7, 12, 15, 10, strw[3], strw[1]),
        (9, 10, 16, 15, strw[4], soi[2]),
        (6, 15, 14, 17, strw[3], strw[1]),
        (11, 14, 20, 12, strw[5], strw[2]),
        (12, 18, 21, 15, strw[4], strw[1]),
        (10, 20, 17, 16, cre[3], strw[2]),
        (16, 19, 25, 21, strw[3], soi[2]),
        (18, 23, 26, 19, strw[4], strw[1]),
        (15, 24, 22, 26, strw[3], strw[1]),
        (20, 17, 26, 23, strw[5], strw[2]),
        # Stray outer wisps for organic farmyard scatter
        (5, 7, 10, 6, strw[3], strw[1]),
        (21, 8, 26, 10, strw[4], strw[2]),
        (6, 23, 11, 25, strw[3], strw[1]),
    ]
    # First lay down subtle 1px ground-hugging darker straw undersides
    for x0, y0, x1, y1, _, sh_col in straw_stalks:
        c.line(x0, y0 + 1, x1, y1 + 1, sh_col)
    # Then draw golden-wheat straw stalks on top
    for x0, y0, x1, y1, hi_col, _ in straw_stalks:
        c.line(x0, y0, x1, y1, hi_col)

    # Small fallen twig & chaff flecks
    c.line(14, 8, 17, 9, wod[3])
    c.px(18, 13, strw[5])
    c.px(13, 21, strw[4])
    c.px(23, 25, strw[4])

    # Helper for flat fallen autumn leaves (3x3 / 4x3 maple & oak leaves with 1px petiole)
    def draw_leaf(lx: int, ly: int, dark: RGBA, mid: RGBA, bright: RGBA, stem_dx: int) -> None:
        c.px(lx, ly, mid)
        c.px(lx - 1, ly, bright)
        c.px(lx + 1, ly, dark)
        c.px(lx, ly - 1, bright)
        c.px(lx, ly + 1, dark)
        c.px(lx - stem_dx, ly - 1, mid)
        c.px(lx + stem_dx, ly + 1, wod[2])  # tiny leaf petiole

    # 7 scattered autumn leaves (crimson maple, burnt orange oak, golden ochre birch)
    draw_leaf(13, 13, mpl[2], mpl[4], mpl[5], 1)
    draw_leaf(20, 10, ora[1], ora[3], ora[4], -1)
    draw_leaf(8, 18, yel[2], yel[3], yel[4], 1)
    draw_leaf(18, 20, mpl[1], mpl[3], mpl[4], -1)
    draw_leaf(25, 16, rft[2], rft[4], rft[5], 1)
    draw_leaf(11, 24, ora[1], ora[2], ora[4], -1)
    draw_leaf(24, 24, yel[1], yel[3], strw[5], 1)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w03-hut-pumpkin-p", 3, 2, "Class B", make_hut_pumpkin_p),
    ("wz-w03-hut-woodpile", 3, 2, "Class A", make_hut_woodpile),
    ("wz-w03-hut-scarecrow", 2, 3, "Class A", make_hut_scarecrow),
    ("wz-w03-hut-well", 2, 3, "Class A", make_hut_well),
    ("wz-w03-hut-doghouse", 2, 2, "Class A", make_hut_doghouse),
    ("wz-w03-hut-cauldron", 2, 2, "Class A", make_hut_cauldron),
    ("wz-w03-hut-wheelbar", 2, 2, "Class A", make_hut_wheelbar),
    ("wz-w03-hut-washline", 3, 2, "Class A", make_hut_washline),
    ("wz-w03-hut-stone-wl", 4, 2, "Class A", make_hut_stone_wl),
    ("wz-w03-hut-straw-dc", 2, 2, "Class C (decal)", make_hut_straw_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W03 Wizarding Grounds - Batch w03_b07 Gamekeeper's Hut, Pumpkin Patch & Cauldron (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
