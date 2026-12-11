#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG03 batch hg03_b02.

World: hunter_gate
Slug: hg03_dungeon_rift_dimensions / Batch: hg03_b02
Title: 레드 게이트·설원 빙하 던전 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left key light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_snow_mound(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Draw a 3/4 sunlit snowdrift pillow with cool ice-blue bottom shadow."""
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    til = R["tile"]

    x_min = max(0, int(cx - rx - 1))
    x_max = min(c.w - 1, int(cx + rx + 1))
    y_min = max(0, int(cy - ry - 1))
    y_max = min(c.h - 1, int(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(rx, 0.1)
            dy = (y - cy) / max(ry, 0.1)
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.80:
                    col = til[3] if dy > 0.2 else cwh[3]
                elif dx + dy < -0.25:
                    col = wht[6]
                elif dy < 0.35:
                    col = cwh[5]
                else:
                    col = gls[5] if dx > 0.2 else cwh[4]
                c.px(x, y, col)


def draw_glacier_spire(
    c: Canvas,
    cx_top: float,
    y_top: int,
    cx_bot: float,
    y_bot: int,
    half_w: int,
    taper_h: int,
) -> None:
    """Draw a sharp translucent pale-blue faceted glacier ice blade."""
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]

    total_h = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / total_h
        cx = cx_top + (cx_bot - cx_top) * t
        if y - y_top < taper_h:
            hw = max(0.8, half_w * ((y - y_top + 1) / max(1, taper_h)))
        else:
            hw = half_w * (0.92 + 0.12 * t)
        lx = int(round(cx - hw))
        rx = int(round(cx + hw))
        ridge = int(round(cx - hw * 0.22))
        for x in range(lx, rx + 1):
            if x == lx:
                col = gls[3] if y < y_top + taper_h else blu[2]
            elif x == rx:
                col = nav[1]
            elif x == ridge:
                col = wht[6]
            elif x < ridge:
                # Sunlit frost-glazed left ice plane
                col = wht[6] if (y - y_top) < taper_h * 0.5 else (cwh[5] if (x + y) % 5 != 0 else gls[6])
            elif x <= cx + hw * 0.38:
                # Translucent pale-cyan center glacier plane
                col = gls[5] if ((y // 3 + x) % 4 != 0) else gls[6]
            else:
                # Deep glacial sapphire right shadow facet
                col = gls[3] if y < y_top + total_h * 0.6 else blu[2]
            c.px(x, y, col)

    # Diagonal internal ice-fracture refraction glints
    for frac in (0.35, 0.65):
        fy = y_top + int(total_h * frac)
        fcx = int(round(cx_top + (cx_bot - cx_top) * frac))
        c.line(fcx - max(1, half_w - 2), fy + 2, fcx + max(1, half_w - 2), fy - 1, wht[6])


# ---------------------------------------------------------------------------
# 1. hg-w03-ice-pil (3x4, 48x64, Class A)
# 거대 빙하 수정 기둥
# ---------------------------------------------------------------------------
def make_ice_pil() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    til = R["tile"]

    c.shadow_under(6, 44, 57, 60, til[1])

    # Sculpted snowdrift collar mound at base (y=48..59)
    draw_snow_mound(c, 24, 54, 18.5, 5.5)

    # Flanking sharp secondary glacier ice blades
    draw_glacier_spire(c, 12, 16, 16, 53, half_w=5, taper_h=12)
    draw_glacier_spire(c, 36, 20, 32, 54, half_w=5, taper_h=11)

    # Towering central jagged glacier spire (y=2..55)
    draw_glacier_spire(c, 22, 2, 24, 55, half_w=7, taper_h=16)

    # Low foreground ice fangs & snow pillows locking spire into snowbank
    draw_glacier_spire(c, 16, 39, 18, 56, half_w=3, taper_h=6)
    draw_glacier_spire(c, 32, 41, 30, 56, half_w=3, taper_h=6)
    draw_snow_mound(c, 13, 56, 7.5, 2.8)
    draw_snow_mound(c, 34, 56, 8.0, 2.8)
    draw_snow_mound(c, 24, 57, 7.0, 2.5)

    return c


# ---------------------------------------------------------------------------
# 2. hg-w03-ice-tnt (4x3, 64x48, Class A)
# 눈 덮인 헌터 조난 텐트
# ---------------------------------------------------------------------------
def make_ice_tnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    org = R["orange"]
    mapl = R["maple"]
    red = R["red"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    tel = R["teal"]
    til = R["tile"]
    nav = R["navy"]

    c.shadow_under(5, 60, 40, 44, til[1])

    # Deep wind-blown snowbank behind & around right flank of tent
    draw_snow_mound(c, 45, 36, 15.0, 7.0)
    draw_snow_mound(c, 20, 38, 15.0, 5.5)

    # Geodesic Expedition Dome Tent Body (cx=29, base y=39, crown y=10, x=9..50)
    for y in range(10, 40):
        t = (y - 10) / 29.0
        hw = int(round(20.5 * (1.0 - (1.0 - t) ** 2.1) ** 0.5))
        lx, rx = 29 - hw, 29 + hw
        for x in range(lx, rx + 1):
            dx = (x - 29) / max(1.0, float(hw))
            if x in (lx, rx) or y == 10 or y == 39:
                col = red[0] if x < 29 else kur[1]
            elif y <= 17 and (dx < 0.35 or y <= 14):
                # Heavy frost & snow cap accumulated across top-left dome crown!
                col = wht[6] if (dx + t < 0.25) else (cwh[5] if dx < 0.15 else gls[5])
            else:
                # High-vis orange ripstop expedition fabric lit from top-left
                if dx < -0.35:
                    col = org[5]
                elif dx < 0.2:
                    col = org[4] if y < 28 else org[3]
                elif dx < 0.62:
                    col = org[2]
                else:
                    col = mapl[2]
            c.px(x, y, col)

    # Crossed geodesic black-and-silver aluminum shock-corded pole ribs curving over dome
    for step in range(28):
        y = 12 + step
        x_arch1 = 16 + (step * 22) // 28
        x_arch2 = 42 - (step * 22) // 28
        if c.get_a(x_arch1, y) == 255:
            c.px(x_arch1, y, kur[1])
            c.px(x_arch1 - 1, y, stl[5])
        if c.get_a(x_arch2, y) == 255:
            c.px(x_arch2, y, kur[1])

    # Front Triangular Zippered Vestibule Entrance Door on Left-Center (x=17..29, y=22..39)
    for y in range(22, 40):
        span = ((y - 22) * 6) // 17
        lx, rx = 23 - span, 23 + span
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                c.px(x, y, kur[0])
            elif x == 23:
                # Center zipper seam leaking faint cyan mana-heater glow inside tent!
                c.px(x, y, tel[4] if y > 28 else kur[2])
            else:
                c.px(x, y, nav[1] if x > 23 else nav[2])
    # Rolled-back orange door tie-back & frost icicles on door brow
    c.px(23, 25, wht[6])
    c.vline(20, 26, 28, gls[6])

    # Foreground Snowdrifts Half-Burying the Right & Lower Tent Skirt (y=32..43)
    draw_snow_mound(c, 42, 38, 14.5, 5.2)
    draw_snow_mound(c, 15, 39, 9.5, 3.8)
    draw_snow_mound(c, 29, 40, 8.0, 3.0)

    # Guy-line stake on left & frost-covered Hunter rucksack propped at x=5..12, y=31..39
    c.line(12, 27, 4, 37, stl[4])
    c.vline(4, 36, 39, red[3])
    c.outline_rect(6, 31, 12, 39, kur[0])
    c.rect(7, 32, 11, 38, nav[2])
    c.hline(7, 11, 32, wht[6])  # snow dusted on top of rucksack
    c.hline(7, 10, 33, cwh[5])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w03-ice-tre (3x4, 48x64, Class A)
# 설원 침엽수(눈 덮인 소나무)
# CRITICAL: Organic irregular clustered multi-lobed foliage puffs (NEVER smooth lollipop ovals!)
# ---------------------------------------------------------------------------
def draw_pine_bough_cluster(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    seed: int,
    snow_cap: bool = True,
) -> None:
    """Sculpt one irregular, ragged drooping evergreen pine bough cluster with jagged needle tips
    and chunky top-left snow accumulation (ZERO smooth oval contours!)."""
    fol = R["foliage"]
    tel = R["teal"]
    kur = R["kuro"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]

    # Build irregular multi-tuft silhouette from 5 offset sub-tufts + hanging jagged needle fringes
    sub_tufts = [
        (cx, cy, rx, ry),
        (cx - rx // 2, cy + 1, max(2, rx // 2 + 1), max(2, ry - 1)),
        (cx + rx // 2, cy + 1, max(2, rx // 2 + 1), max(2, ry - 1)),
        (cx - rx // 4, cy - max(1, ry // 3), max(2, rx // 2), max(2, ry // 2 + 1)),
        (cx + rx // 3, cy + max(1, ry // 3), max(2, rx // 2), max(2, ry // 2)),
    ]

    pts: set[tuple[int, int]] = set()
    for tcx, tcy, trx, try_ in sub_tufts:
        for y in range(tcy - try_ - 1, tcy + try_ + 2):
            for x in range(tcx - trx - 1, tcx + trx + 2):
                dx = (x - tcx) / max(1.0, float(trx))
                dy = (y - tcy) / max(1.0, float(try_))
                # Deterministic ragged needle perturbation (breaks any smooth curve!)
                jag = (((x * 13 + y * 7 + seed * 5) % 7) - 3) * 0.11
                if dx * dx + dy * dy + jag <= 0.96:
                    pts.add((x, y))

    # Add drooping ragged pine-needle fringe teeth hanging from underside of bough
    for x in range(cx - rx, cx + rx + 1, 2):
        tooth_len = 1 + ((x * 3 + seed) % 3)
        y_lows = [y for (px_x, y) in pts if px_x == x]
        if y_lows:
            yb = max(y_lows)
            for ty in range(yb + 1, yb + 1 + tooth_len):
                pts.add((x, ty))

    # Shade deep dark-teal pine needles in clustered 2-4px pockets
    for (x, y) in sorted(pts):
        rel_y = (y - (cy - ry)) / max(1.0, float(2 * ry + 2))
        rel_x = (x - (cx - rx)) / max(1.0, float(2 * rx + 1))
        has_below = (x, y + 1) in pts
        pocket = ((x // 2) * 5 + (y // 2) * 3 + seed) % 5
        if not has_below or rel_y > 0.78:
            # Deep cool pine-needle underside recess shadow
            col = fol[0] if rel_x > 0.45 else fol[1]
        elif rel_y > 0.52:
            col = fol[2] if (pocket < 3 and rel_x < 0.7) else fol[1]
        else:
            col = tel[2] if (rel_x < 0.45 and pocket != 0) else fol[3]
        c.px(x, y, col)

    # Drape chunky irregular snow pillow over the upper crown of the bough (leaving ragged needle tips exposed below!)
    if snow_cap:
        for x in range(cx - rx + 1, cx + rx):
            col_ys = sorted(y for (px_x, y) in pts if px_x == x)
            if len(col_ys) < 2:
                continue
            y_top = col_ys[0]
            # Irregular chunky snow depth (thicker on top-left, thinner/broken on right)
            rel_x = (x - (cx - rx)) / max(1.0, float(2 * rx))
            base_depth = 3 if rel_x < 0.58 else 2
            drip = 1 if ((x * 5 + seed) % 4 == 0) else 0
            snow_h = min(len(col_ys) - 1, base_depth + drip)
            for dy in range(snow_h):
                yy = y_top + dy
                if dy == 0:
                    scol = wht[6] if rel_x < 0.68 else cwh[5]
                elif dy == snow_h - 1:
                    scol = gls[5] if rel_x > 0.5 else cwh[4]
                else:
                    scol = wht[6] if rel_x < 0.42 else cwh[5]
                c.px(x, yy, scol)
    # Dark soft pine contour on extreme shady right tips
    for (x, y) in pts:
        if x > cx + rx - 1 and (x + 1, y) not in pts:
            c.px(x, y, kur[0])


def make_ice_tre() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wod = R["wood"]
    til = R["tile"]
    fol = R["foliage"]

    # Ground contact shadow on snowfield
    c.shadow_under(7, 42, 57, 61, til[1])

    # Lumpy multi-pillow snow mound around root base (y=52..60)
    draw_snow_mound(c, 24, 56, 15.5, 4.2)
    draw_snow_mound(c, 16, 57, 7.5, 2.8)
    draw_snow_mound(c, 32, 57, 8.0, 2.8)

    # Furrowed dark-bark pine trunk & flared roots emerging out of snow (x=20..27, y=14..56)
    for y in range(14, 56):
        flare = 2 if y >= 53 else (1 if y >= 48 else 0)
        for x in range(21 - flare, 27 + flare):
            if x == 21 - flare:
                col = dw[1]
            elif x == 27 + flare - 1:
                col = dw[0]
            elif x <= 23:
                col = wod[3] if (y % 3 != 0) else wod[2]
            else:
                col = dw[2] if (y % 4 != 0) else dw[1]
            c.px(x, y, col)

    # Interior dark pine core shadow behind layered boughs so gaps show deep forest depth (never empty holes)
    for ty, hw in ((22, 6), (30, 10), (39, 13), (46, 11)):
        c.ellipse(24, ty, hw, 4.5, fol[0])

    # Tier 4 (Lowest wide sweeping boughs, y=42..51) — 4 distinct asymmetric multi-lobed bough clusters!
    draw_pine_bough_cluster(c, cx=11, cy=45, rx=7, ry=4, seed=11, snow_cap=True)
    draw_pine_bough_cluster(c, cx=37, cy=46, rx=7, ry=4, seed=17, snow_cap=True)
    draw_pine_bough_cluster(c, cx=18, cy=48, rx=7, ry=4, seed=23, snow_cap=True)
    draw_pine_bough_cluster(c, cx=30, cy=48, rx=7, ry=4, seed=29, snow_cap=True)

    # Glimpse of dark branch forks above tier 4
    c.rect(22, 41, 25, 44, dw[1])

    # Tier 3 (Broad lower-mid boughs, y=32..42) — 4 overlapping ragged bough puffs
    draw_pine_bough_cluster(c, cx=13, cy=35, rx=7, ry=4, seed=31, snow_cap=True)
    draw_pine_bough_cluster(c, cx=35, cy=36, rx=7, ry=4, seed=37, snow_cap=True)
    draw_pine_bough_cluster(c, cx=20, cy=38, rx=6, ry=4, seed=41, snow_cap=True)
    draw_pine_bough_cluster(c, cx=29, cy=38, rx=6, ry=4, seed=43, snow_cap=True)

    # Tier 2 (Upper-mid boughs, y=22..31) — 3 distinct asymmetric clusters
    draw_pine_bough_cluster(c, cx=16, cy=25, rx=6, ry=4, seed=47, snow_cap=True)
    draw_pine_bough_cluster(c, cx=32, cy=26, rx=6, ry=4, seed=53, snow_cap=True)
    draw_pine_bough_cluster(c, cx=24, cy=28, rx=6, ry=4, seed=59, snow_cap=True)

    # Tier 1 (Upper shoulder & irregular pointed pine leader crown, y=4..21) — 4 tight organic tufts!
    draw_pine_bough_cluster(c, cx=19, cy=17, rx=5, ry=3, seed=61, snow_cap=True)
    draw_pine_bough_cluster(c, cx=29, cy=18, rx=5, ry=3, seed=67, snow_cap=True)
    draw_pine_bough_cluster(c, cx=24, cy=13, rx=5, ry=3, seed=71, snow_cap=True)
    draw_pine_bough_cluster(c, cx=23, cy=7, rx=3, ry=3, seed=73, snow_cap=True)
    # Jagged pine leader needle sprig at very apex (y=3..5)
    c.vline(23, 3, 5, fol[2])
    c.px(22, 4, R["white"][6])
    c.px(24, 5, fol[1])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w03-ice-obl (2x4, 32x64, Class A)
# 서리 낀 룬 오벨리스크
# ---------------------------------------------------------------------------
def make_ice_obl() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur = R["kuro"]
    stn = R["stone"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    cwh = R["coolwhite"]

    c.shadow_under(5, 28, 57, 60, til[1])

    # Snow-covered stepped ancient stone plinth (x=4..27, y=47..59)
    draw_snow_mound(c, 16, 57, 12.0, 3.2)
    c.outline_rect(6, 47, 25, 57, kur[0])
    c.rect(7, 48, 24, 50, cwh[5])  # snow-mantled 3/4 plinth top shelf
    c.hline(7, 20, 48, wht[6])
    c.rect(7, 51, 24, 56, stn[1])
    c.vline(7, 51, 56, stn[3])

    # Tall Tapered 3/4 Ancient Dark-Stone Obelisk Shaft (y=11..48) + Pyramidion Apex (y=3..11)
    # Pyramidion apex cap (y=3..11)
    for y in range(3, 12):
        hw = max(1, ((y - 2) * 6) // 9)
        lx, rx = 15 - hw, 16 + hw
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                col = kur[0]
            elif x <= 15:
                # Heavy frost & snow crust on sunlit left apex facet
                col = wht[6] if y <= 8 else cwh[5]
            else:
                col = til[3] if x <= 18 else stn[1]
            c.px(x, y, col)

    # Main Obelisk Shaft with 3/4 front face (x=10..20) + shaded right side bevel (x=21..23)
    for y in range(12, 48):
        widen = 1 if y >= 32 else 0
        lx = 10 - widen
        rx_front = 19 + widen
        rx_side = 22 + widen
        c.px(lx, y, kur[0])
        c.px(rx_side, y, kur[0])
        for x in range(lx + 1, rx_front + 1):
            c.px(x, y, stn[2] if (x + y) % 7 != 0 else til[2])
        c.px(lx + 1, y, til[4] if y < 26 else stn[3])  # frosted left stone edge
        for x in range(rx_front + 1, rx_side):
            c.px(x, y, kur[1])

    # Frosted rime ledges & tiny icicles hanging at y=12 and y=31
    c.hline(10, 20, 12, wht[6])
    c.vline(11, 13, 16, gls[6])
    c.vline(19, 13, 15, gls[5])
    c.hline(9, 16, 31, cwh[5])
    c.vline(10, 32, 34, gls[6])

    # Glowing Cyan Ancient Runes Carved Vertically Down Front Face (x=13..17, y=16..44)
    rune_glyphs = [
        [(15, 16), (13, 18), (15, 20), (17, 18), (15, 19)],  # diamond rune
        [(15, 23), (15, 24), (15, 25), (13, 24), (17, 24), (14, 27), (16, 27)],  # bind rune
        [(14, 33), (16, 33), (15, 34), (15, 35), (13, 36), (17, 36), (15, 37)],  # frost sigil
        [(15, 40), (14, 41), (16, 41), (15, 42), (15, 43), (15, 44)],  # anchor rune
    ]
    for glyph in rune_glyphs:
        for idx, (gx, gy) in enumerate(glyph):
            c.px(gx, gy, wht[6] if idx == 0 else tel[5])
            if c.get_a(gx + 1, gy) == 255 and (gx + 1, gy) not in glyph:
                c.px(gx + 1, gy, gls[4])

    # Foreground snowdrift hugging obelisk base
    draw_snow_mound(c, 13, 56, 7.0, 2.5)

    return c


# ---------------------------------------------------------------------------
# 5. hg-w03-ice-sta (3x3, 48x48, Class A)
# 얼음에 봉인된 마수 석상
# ---------------------------------------------------------------------------
def make_ice_sta() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    til = R["tile"]
    red = R["red"]
    kur = R["kuro"]
    stn = R["stone"]

    c.shadow_under(5, 44, 42, 45, til[1])

    # Carved ancient dark-stone plinth under the ice block (x=6..41, y=38..44)
    c.outline_rect(6, 38, 41, 44, kur[0])
    c.rect(7, 39, 40, 40, stn[3])
    c.rect(7, 41, 40, 43, stn[1])

    # Jagged 3/4 Translucent Glacier Ice Block Monolith (x=7..40, y=4..39)
    # 3/4 Fractured Ice Top Plane (y=4..12)
    for y in range(4, 13):
        indent = max(0, (9 - y))
        lx, rx = 8 + indent, 39 - indent // 2
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 4:
                c.px(x, y, blu[3])
            else:
                c.px(x, y, wht[6] if (x + y < 32) else cwh[5])
    c.hline(8, 38, 12, wht[6])  # razor-crisp front top ice ridge

    # Front (x=8..33) & Right Side (x=34..39) Translucent Ice Elevation (y=13..38)
    c.outline_rect(7, 12, 40, 39, nav[1])
    for y in range(13, 39):
        for x in range(8, 34):
            c.px(x, y, gls[5] if ((x + y) % 6 != 0) else gls[4])
        c.px(34, y, wht[6] if y < 28 else gls[6])  # vertical corner refraction edge
        for x in range(35, 40):
            c.px(x, y, blu[3] if y < 26 else blu[2])

    # --- Ferocious Horned Beast Silhouette Frozen Solid Inside the Ice Core (x=12..31, y=14..36) ---
    # Snarling wolf/ice-bear head & curved horns on upper-left (x=13..24, y=15..25)
    c.rect(15, 17, 23, 24, nav[1])
    c.rect(12, 20, 16, 23, nav[1])  # snarling muzzle pointing left
    # Swept-back beast horns
    c.line(18, 17, 22, 14, nav[0])
    c.line(21, 17, 26, 15, nav[0])
    # Muscular hunched shoulders, torso & clawed foreleg frozen mid-strike (y=19..36)
    c.rect(18, 19, 29, 30, nav[1])
    c.rect(17, 22, 27, 29, nav[0])
    # Raised clawed forepaw on left & braced hind leg on right
    c.rect(12, 26, 16, 33, nav[1])
    c.px(11, 27, tile_dk := til[1])
    c.px(11, 29, tile_dk)
    c.rect(24, 29, 30, 36, nav[1])
    c.rect(17, 30, 21, 36, nav[1])
    # Glowing crimson beast eye piercing dimly through the ice!
    c.px(15, 20, red[5])
    c.px(16, 20, red[3])

    # Translucent foreground ice glaze & diagonal specular frost cracks OVER the frozen silhouette!
    c.line(10, 22, 22, 14, wht[6])
    c.line(14, 33, 30, 18, gls[6])
    c.line(21, 35, 32, 25, wht[6])
    # Semi-veiling pale cyan frost streaks across beast torso so it clearly reads as INSIDE the ice
    for gx, gy in ((19, 21), (20, 21), (23, 24), (24, 24), (18, 27), (26, 28)):
        c.px(gx, gy, gls[4])

    # Snowdrifts & jagged ice splinters around plinth base
    draw_snow_mound(c, 12, 42, 6.5, 2.4)
    draw_snow_mound(c, 36, 42, 6.5, 2.4)

    return c


# ---------------------------------------------------------------------------
# 6. hg-w03-ice-fir (2x2, 32x32, Class C)
# 꺼져가는 설원 야영 모닥불
# ---------------------------------------------------------------------------
def make_ice_fir() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stn = R["stone"]
    dw = R["darkwood"]
    wod = R["wood"]
    red = R["red"]
    org = R["orange"]
    aka = R["aka"]
    wht = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]

    # Melted snow apron ring around firepit (cx=15.5, cy=18)
    draw_snow_mound(c, 15.5, 18.5, 13.5, 9.0)
    # Dark thawed ash/charcoal pit center (cx=15.5, cy=18)
    c.ellipse(15.5, 18.0, 9.0, 5.5, kur[0])
    c.ellipse(15.5, 18.0, 7.5, 4.4, dw[1])

    # Ring of 8 Frosted Stones cradling the firepit
    stones = [
        (8, 14, 3, 2), (13, 12, 3, 2), (18, 12, 3, 2), (22, 14, 3, 2),
        (6, 18, 3, 3), (23, 18, 3, 3), (10, 21, 4, 3), (17, 21, 4, 3),
    ]
    for sx, sy, sw, sh in stones:
        c.outline_rect(sx, sy, sx + sw, sy + sh, kur[0])
        c.rect(sx + 1, sy + 1, sx + sw - 1, sy + sh - 1, stn[2])
        # Frost rime on outer stone tops, warm orange ember bounce on inner edges!
        c.hline(sx + 1, sx + sw - 1, sy, cwh[5] if sy <= 14 else stn[4])
        if sy <= 14:
            c.px(sx + 1, sy, wht[6])

    # Crossed Charred Firewood Logs inside Pit (x=10..21, y=14..20)
    c.line(10, 19, 21, 15, dw[1])
    c.line(10, 18, 21, 14, wod[2])
    c.line(11, 14, 20, 20, dw[0])
    c.line(11, 15, 20, 19, dw[2])

    # Glowing Dying Orange-Crimson Embers & Tiny Flickering Flame Tongue in Center (x=13..18, y=13..19)
    c.rect(13, 16, 18, 19, red[2])
    c.rect(14, 16, 17, 18, org[3])
    c.px(15, 17, org[5])
    c.px(16, 17, aka[7])
    c.px(14, 18, red[4])
    c.px(17, 16, org[4])
    # Tiny dying flame lick & thin cool wisp of smoke rising
    c.px(15, 15, org[4])
    c.px(16, 14, org[5])
    c.px(15, 14, red[3])
    c.px(16, 11, til[4])
    c.px(15, 9, cwh[3])
    c.px(16, 7, til[3])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w03-ice-rck (3x2, 48x32, Class C)
# 눈 쌓인 빙하 암벽 바위
# ---------------------------------------------------------------------------
def make_ice_rck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    til = R["tile"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]

    c.shadow_under(5, 44, 26, 29, til[1])

    # Main Left-Center Angular Glacial Rock Crag (x=4..33, y=6..27) + Secondary Right Outcrop (x=26..43, y=11..27)
    for y in range(7, 28):
        lx = 4 + max(0, (12 - y))
        rx = 33 if y < 12 else 43 - max(0, (y - 23) * 2)
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 27:
                c.px(x, y, kur[0])
            else:
                # Faceted dark glacial basalt planes
                if x < 18:
                    c.px(x, y, stn[2] if (x + y) % 5 != 0 else til[2])
                elif x < 29:
                    c.px(x, y, kur[2] if y < 21 else kur[1])
                elif x < 36:
                    c.px(x, y, stn[2])
                else:
                    c.px(x, y, kur[1])
    # Vertical rock fissure separating main crag and right boulder shoulder
    c.line(27, 14, 29, 26, kur[0])
    c.line(17, 14, 15, 25, kur[1])

    # Thick Crisp 3/4 Snow Caps Mantling Both Rock Crowns!
    draw_snow_mound(c, 18.5, 10.5, 11.5, 4.5)
    draw_snow_mound(c, 34.0, 14.5, 8.2, 3.5)
    # Extra bright top-left snow ridge & hanging mini icicles beneath snow overhang
    c.hline(10, 24, 7, wht[6])
    for ix, iy, ih in ((12, 15, 3), (21, 15, 4), (32, 18, 3), (38, 18, 2)):
        c.vline(ix, iy, iy + ih - 1, gls[6])
        c.px(ix, iy, cwh[5])

    # Small snowdrifts tucked at front rock toe
    draw_snow_mound(c, 11, 26, 6.0, 2.0)
    draw_snow_mound(c, 37, 26, 5.5, 2.0)

    return c


# ---------------------------------------------------------------------------
# 8. hg-w03-ice-arc (4x3, 64x48, Class A)
# 고드름 매달린 얼음 아치
# ---------------------------------------------------------------------------
def make_ice_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    til = R["tile"]

    # Ground shadows under left and right glacier arch piers (center x=20..43 open!)
    c.shadow_under(3, 20, 42, 45, til[1])
    c.shadow_under(44, 61, 42, 45, til[1])

    # Sweeping Natural Blue-Ice Cavern Arch Silhouette (x=3..60, y=3..44)
    for y in range(3, 45):
        # Outer silhouette tapers slightly toward snow crown
        out_indent = max(0, (11 - y) * 2 // 3)
        x_out_l = 3 + out_indent
        x_out_r = 60 - out_indent

        for x in range(x_out_l, x_out_r + 1):
            # Carve central passable archway opening below y=17 (elliptical vault x=18..45, y=17..44)
            if y >= 17:
                arch_dy = max(0.0, (29.0 - y) / 12.0) if y < 29 else 0.0
                inner_hw = int(round(13.5 * (1.0 - arch_dy * arch_dy) ** 0.5))
                if 31 - inner_hw < x < 32 + inner_hw:
                    continue

            # Determine shading across 3/4 snow-crowned top span & faceted blue-ice piers
            is_outer = (x in (x_out_l, x_out_r) or y == 44)
            if is_outer:
                col = nav[1] if x > 32 else blu[3]
            elif y <= 10:
                # 3/4 Thick snow-mantled top crest of ice arch
                col = wht[6] if (x + y < 44) else (cwh[5] if y <= 8 else gls[6])
            elif y <= 16:
                # Upper faceted translucent glacier brow
                col = gls[6] if x < 26 else (gls[5] if x < 44 else blu[3])
            else:
                # Left & Right faceted glacier ice pillars
                if x < 31:
                    rel = x - x_out_l
                    col = wht[6] if rel <= 2 else (gls[5] if rel <= 8 else blu[3])
                else:
                    rel = x - (32 + 13)
                    col = nav[2] if rel <= 2 else (gls[5] if rel <= 8 else blu[2])
            c.px(x, y, col)

    # Diagonal internal glacier facet fracture lines on left & right piers
    c.line(6, 28, 16, 20, wht[6])
    c.line(7, 37, 17, 30, gls[6])
    c.line(48, 25, 57, 19, gls[6])
    c.line(47, 36, 58, 29, gls[5])

    # Razor-Sharp Translucent Icicles Hanging from the Arch Vault Brow!
    icicles = [
        (20, 21, 6), (23, 19, 8), (26, 18, 5), (29, 17, 9),
        (32, 17, 6), (35, 17, 10), (38, 18, 5), (41, 19, 7), (44, 21, 5),
    ]
    for ix, iy, ih in icicles:
        for dy in range(ih):
            yy = iy + dy
            c.px(ix, yy, wht[6] if dy < ih // 2 else gls[6])
            if dy < ih // 2:
                c.px(ix + 1, yy, blu[3])

    # Snowdrift pillows hugging both pier bases
    draw_snow_mound(c, 11, 43, 8.0, 2.6)
    draw_snow_mound(c, 52, 43, 8.0, 2.6)

    return c


# ---------------------------------------------------------------------------
# 9. hg-w03-ice-chs (3x2, 48x32, Class B)
# 서리 봉인 던전 보물상자
# ---------------------------------------------------------------------------
def make_ice_chs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wod = R["wood"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    wht = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]

    c.shadow_under(6, 43, 26, 29, til[1])
    draw_snow_mound(c, 24, 27, 18.0, 2.8)

    # Ancient Iron-Bound Chest Silhouette (x=7..40, 3/4 vaulted lid y=5..14, front box y=15..26)
    c.outline_rect(7, 6, 40, 26, kur[0])

    # 3/4 Vaulted Timber & Frost-Glazed Lid Plane (y=6..14)
    for y in range(7, 15):
        c.hline(8, 39, y, wod[3] if y <= 10 else dw[3])
    # Heavy iron lid straps at x=9..11, 22..25, 36..38
    for sx0, sx1 in ((8, 10), (22, 25), (37, 39)):
        c.rect(sx0, 7, sx1, 14, ibu[4])
        c.vline(sx0, 7, 14, stl[6])

    # Thick Glittering Blue Frost & Snow Crust Frozen Across Top-Left & Center of Lid!
    draw_snow_mound(c, 17, 8, 10.0, 3.2)
    for fx, fy in ((25, 9), (26, 9), (27, 10), (28, 9), (29, 11), (31, 10)):
        c.px(fx, fy, gls[6])
        c.px(fx, fy + 1, gls[4])

    # Chest Front Elevation (y=15..25)
    c.hline(8, 39, 14, stl[5])  # lid rim band
    c.hline(8, 39, 15, kur[0])
    c.rect(8, 16, 39, 25, dw[2])
    c.hline(8, 39, 19, dw[1])   # plank seam
    # Iron front straps + frost glaze creeping up bottom corners
    for sx0, sx1 in ((8, 10), (37, 39)):
        c.rect(sx0, 16, sx1, 25, ibu[3])
        c.vline(sx0, 16, 25, stl[5])
    # Frost rime patches on lower front planks
    c.rect(9, 22, 16, 25, gls[4])
    c.hline(10, 14, 24, cwh[5])
    c.rect(31, 23, 38, 25, gls[3])

    # Glowing Cyan Frost-Rune Lock Escutcheon in Center (x=21..26, y=13..21)
    c.outline_rect(21, 13, 26, 21, kur[0])
    c.rect(22, 14, 25, 20, stl[4])
    c.rect(23, 16, 24, 18, tel[5])  # glowing frost-seal core
    c.px(23, 16, wht[6])

    # Sharp mini icicles hanging off lid lip!
    for ix, ih in ((12, 3), (15, 4), (19, 2), (28, 3)):
        c.vline(ix, 15, 15 + ih - 1, gls[6])
        c.px(ix, 15, wht[6])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w03-ice-crk (3x2, 48x32, Class D, decal=true)
# 갈라진 푸른 빙판 바닥
# ---------------------------------------------------------------------------
def make_ice_crk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    gls = R["glass"]
    til = R["tile"]
    cwh = R["coolwhite"]
    blu = R["blue"]

    # Walkable low-contrast irregular translucent glacier ice sheet patch
    for y in range(3, 29):
        for x in range(3, 45):
            dx = (x - 24.0) / 20.0
            dy = (y - 15.5) / 12.0
            jag = (((x * 11 + y * 7) % 7) - 3) * 0.05
            dist = dx * dx + dy * dy + jag
            if dist > 1.0:
                continue
            if dist > 0.80:
                c.px(x, y, til[4])
            else:
                band = ((x + y * 2) // 5) % 3
                c.px(x, y, gls[4] if band == 0 else (til[5] if band == 1 else gls[5]))

    # Branching spiderweb glacier stress-fracture lines (deep blue fissure + crisp pale frost lip)
    cracks = [
        (22, 15, 9, 10),
        (22, 15, 12, 22),
        (22, 15, 36, 11),
        (22, 15, 38, 21),
        (22, 15, 25, 7),
        (28, 13, 33, 8),
        (15, 13, 11, 16),
        (30, 18, 26, 24),
    ]
    for x0, y0, x1, y1 in cracks:
        c.line(x0, y0, x1, y1, blu[2])
        if c.get_a(x0, y0 - 1) == 255:
            c.line(x0, y0 - 1, x1, y1 - 1, cwh[4])
    c.px(22, 15, cwh[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w03-ice-pil", 3, 4, "Class A", make_ice_pil),
    ("hg-w03-ice-tnt", 4, 3, "Class A", make_ice_tnt),
    ("hg-w03-ice-tre", 3, 4, "Class A", make_ice_tre),
    ("hg-w03-ice-obl", 2, 4, "Class A", make_ice_obl),
    ("hg-w03-ice-sta", 3, 3, "Class A", make_ice_sta),
    ("hg-w03-ice-fir", 2, 2, "Class C", make_ice_fir),
    ("hg-w03-ice-rck", 3, 2, "Class C", make_ice_rck),
    ("hg-w03-ice-arc", 4, 3, "Class A", make_ice_arc),
    ("hg-w03-ice-chs", 3, 2, "Class B", make_ice_chs),
    ("hg-w03-ice-crk", 3, 2, "Class D (decal)", make_ice_crk),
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
    cell_w, cell_h = 300, 318
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG03 Dungeon Rift Dimensions - Batch hg03_b02 Red Gate Snow Glacier Dungeon (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(150, 166, 190, 255),
        )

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
