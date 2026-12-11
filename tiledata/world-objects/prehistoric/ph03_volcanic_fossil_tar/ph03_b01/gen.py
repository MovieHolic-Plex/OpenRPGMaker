#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH03 batch ph03_b01.

Slug: ph03_volcanic_fossil_tar / Batch: ph03_b01
Title: 현무암 주상절리·흑요석 노두·화산 유리 암석군 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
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
            rgb: RGBA = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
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

    def get_alpha(self, x: int, y: int) -> int:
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def hex_column(
        self,
        cx: int,
        top_y: int,
        bot_y: int,
        rx: int,
        ry: int,
        c_top: RGBA,
        c_lip: RGBA,
        c_left: RGBA,
        c_mid: RGBA,
        c_right: RGBA,
        c_seam: RGBA,
    ) -> None:
        """Draw a true 3/4 hexagonal basalt prism with flat top polygon + 3 vertical facets."""
        # 6 vertices of foreshortened 3/4 horizontal hexagon centered at (cx, top_y + ry)
        cy = top_y + ry
        x_l = cx - rx
        x_ml = cx - max(1, rx // 2)
        x_mr = cx + max(1, rx // 2)
        x_r = cx + rx
        y_t = top_y
        y_m = cy
        y_b = top_y + 2 * ry

        # Vertical front 3 prism facets extending down to bot_y
        if bot_y > y_m:
            self.poly([(x_l, y_m), (x_ml, y_b), (x_ml, bot_y - 1), (x_l, bot_y - max(1, ry))], c_left)
            self.rect(x_ml, y_b, x_mr, bot_y, c_mid)
            self.poly([(x_mr, y_b), (x_r, y_m), (x_r, bot_y - max(1, ry)), (x_mr, bot_y - 1)], c_right)
            # Vertical joint seams
            self.vline(x_l, y_m, bot_y - max(1, ry), c_seam)
            self.vline(x_ml, y_b, bot_y, c_seam)
            self.vline(x_mr, y_b, bot_y, c_seam)
            self.vline(x_r, y_m, bot_y - max(1, ry), c_seam)
            self.hline(x_ml, x_mr, bot_y, c_seam)

        # Flat 3/4 hexagonal top cap
        top_pts = [(x_ml, y_t), (x_mr, y_t), (x_r, y_m), (x_mr, y_b), (x_ml, y_b), (x_l, y_m)]
        self.poly(top_pts, c_top)
        # Crisp front bevel lip & dark back outline of hex top
        self.line(x_l, y_m, x_ml, y_t, c_seam)
        self.hline(x_ml, x_mr, y_t, c_seam)
        self.line(x_mr, y_t, x_r, y_m, c_seam)
        self.line(x_l + 1, y_m, x_ml, y_b - 1, c_lip)
        self.hline(x_ml, x_mr, y_b - 1, c_lip)
        self.hline(x_ml, x_mr, y_b, c_seam)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if self.buf[y, x, 3] == 0:
                    dx = (x - cx) / max(rx, 0.1)
                    dy = (y - cy) / max(ry, 0.1)
                    if dx * dx + dy * dy <= 1.0:
                        self.px(x, y, col)

    def outline_mask(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    has_nb = (
                        (x > 0 and snap[y, x - 1] > 0)
                        or (x + 1 < self.w and snap[y, x + 1] > 0)
                        or (y > 0 and snap[y - 1, x] > 0)
                        or (y + 1 < self.h and snap[y + 1, x] > 0)
                    )
                    if has_nb:
                        self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w03-bas-col (3x4 = 48x64, Class A)
# Clustered dark grey hexagonal basalt columns stepping up at staggered volcanic heights.
# ---------------------------------------------------------------------------
def make_bas_col() -> Canvas:
    c = Canvas(3, 4)
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    pav = R["pavement"]

    # Back-to-front staggered hexagonal basalt column cluster
    columns = [
        # (cx, top_y, bot_y, rx, ry, top_col, lip_col)
        (17, 10, 48, 5, 3, stn[3], stn[5]),
        (27, 5, 50, 6, 3, stn[4], stn[6]),
        (36, 16, 51, 5, 3, pav[3], pav[5]),
        (10, 22, 53, 5, 3, stn[3], stn[5]),
        (22, 18, 55, 6, 3, pav[4], stn[5]),
        (32, 26, 56, 5, 3, stn[3], pav[5]),
        (14, 34, 57, 5, 3, pav[3], pav[5]),
        (39, 35, 56, 4, 2, stn[2], stn[4]),
        (25, 32, 59, 5, 3, stn[4], stn[5]),
        (19, 43, 59, 4, 2, pav[3], stn[4]),
        (33, 42, 58, 4, 2, pav[2], pav[4]),
    ]
    for cx, ty, by, rx, ry, c_top, c_lip in columns:
        c.hex_column(cx, ty, by, rx, ry, c_top, c_lip, kur[4], asp[2], kur[1], kur[0])
        # Subtle horizontal cooling joint crack across tall column shafts
        if by - ty > 22:
            jy = ty + 2 * ry + (by - ty) // 2
            c.hline(cx - rx // 2, cx + rx // 2, jy, kur[0])
            c.hline(cx - rx // 2, cx + rx // 2, jy + 1, kur[3])

    c.outline_mask(kur[0])
    c.shadow_ellipse(25.5, 58.5, 20.0, 4.5, kur[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w03-bas-obs (3x3 = 48x48, Class A)
# Jagged glossy blue-black volcanic obsidian blades jutting from dark basalt scree.
# ---------------------------------------------------------------------------
def make_bas_obs() -> Canvas:
    c = Canvas(3, 3)
    kur = R["kuro"]
    ink = R["ink"]
    gls = R["glass"]
    til = R["tile"]
    nav = R["navy"]
    cwh = R["coolwhite"]
    whi = R["white"]

    # Base mound of fractured dark basalt scree (x=5..43, y=31..43)
    c.ellipse(24.0, 38.0, 18.5, 5.5, kur[1])
    c.ellipse(23.5, 36.8, 16.0, 4.5, kur[2])

    # Jagged glossy obsidian glass spires with distinct 3/4 sunlit left bevel, top facet, and dark mirror right face
    blades = [
        # (tip_x, tip_y, left_x, right_x, base_y, ridge_x)
        (15, 13, 8, 20, 38, 14),
        (33, 15, 27, 40, 38, 34),
        (24, 5, 16, 32, 40, 23),   # central hero obsidian monolith
        (11, 24, 5, 16, 40, 10),
        (37, 25, 31, 43, 40, 37),
        (21, 22, 15, 27, 42, 20),
    ]
    for tx, ty, lx, rx, by, rx_mid in blades:
        # Left sunlit volcanic glass facet
        c.poly([(tx, ty), (rx_mid, ty + 5), (rx_mid, by), (lx, by - 2)], til[2])
        # Right deep blue-black mirror facet
        c.poly([(tx, ty), (rx, by - 2), (rx_mid, by), (rx_mid, ty + 5)], gls[0])
        # Conchoidal glossy reflection bands across facets
        c.line(tx, ty, lx + 1, by - 2, gls[4])
        c.line(tx, ty + 1, rx_mid, ty + 5, cwh[5])
        c.vline(rx_mid, ty + 5, by, gls[5])
        # Diagonal razor glass reflection streaks
        mid_y = (ty + by) // 2
        c.line(lx + 2, mid_y + 2, rx_mid - 1, mid_y - 3, gls[5])
        c.line(rx_mid + 1, mid_y, rx - 2, mid_y + 4, nav[2])
        # Dark outline separating overlapping shards
        c.line(tx, ty, rx, by - 2, ink[0])
        c.hline(lx + 1, rx - 1, by, ink[0])

    c.outline_mask(ink[0])
    c.shadow_ellipse(25.0, 41.5, 19.5, 4.5, kur[0])

    # Crisp pure-white volcanic glass glints AFTER outline
    for gx, gy in [(23, 8), (22, 17), (14, 16), (33, 18), (20, 26)]:
        c.px(gx, gy, whi[6])
        c.px(gx, gy + 1, gls[6])

    return c


# ---------------------------------------------------------------------------
# 3. ph-w03-bas-arc (4x3 = 64x48, Class A)
# Dark weathered volcanic basalt bridge arch glowing faintly with warm embers underneath.
# ---------------------------------------------------------------------------
def make_bas_arc() -> Canvas:
    c = Canvas(4, 3)
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    pav = R["pavement"]
    red = R["red"]
    org = R["orange"]
    rft = R["rooftile"]

    # Left & right abutment rock piers (x=4..20 and x=43..59, y=14..43)
    c.poly([(4, 41), (20, 43), (21, 16), (7, 15)], kur[2])
    c.poly([(43, 43), (59, 41), (56, 15), (42, 16)], kur[1])
    # Hexagonal column ribs on piers
    c.hex_column(10, 18, 42, 4, 2, stn[3], stn[4], kur[4], asp[2], kur[1], kur[0])
    c.hex_column(16, 22, 43, 4, 2, pav[3], pav[4], kur[3], asp[2], kur[1], kur[0])
    c.hex_column(47, 22, 43, 4, 2, pav[3], pav[4], kur[3], asp[1], kur[1], kur[0])
    c.hex_column(53, 18, 42, 4, 2, stn[2], stn[4], kur[3], asp[2], kur[0], kur[0])

    # Recessed dark volcanic arch vault shadow underneath span (x=18..45, y=19..40)
    c.poly([(18, 41), (21, 24), (31, 20), (42, 24), (45, 41)], kur[0])

    # Broad 3/4 weathered basalt arch span deck (top plane y=7..16 + front arch fascia y=16..24)
    c.poly([(8, 13), (21, 8), (42, 8), (55, 13), (53, 18), (41, 15), (22, 15), (10, 18)], stn[3])
    c.poly([(11, 12), (22, 9), (41, 9), (51, 12), (49, 15), (40, 13), (23, 13), (13, 15)], stn[4])
    # Ash pockets on top bridge plane
    c.hline(23, 39, 10, stn[5])
    c.hline(25, 36, 11, pav[5])
    # Front elevation fascia of the basalt bridge span
    c.poly([(10, 17), (22, 14), (41, 14), (53, 17), (50, 24), (41, 20), (22, 20), (13, 24)], asp[2])
    c.hline(22, 41, 14, stn[5])  # crisp 1px front bridge lip
    # Vertical basalt fracture lines across fascia
    for fx in (19, 26, 32, 38, 45):
        c.vline(fx, 15, 20, kur[0])
        c.vline(fx + 1, 15, 19, kur[4])

    c.outline_mask(kur[0])
    c.shadow_ellipse(32.0, 43.0, 27.5, 4.0, kur[0])

    # Warm glowing magma ember bed & under-arch heat reflection (drawn AFTER outline!)
    c.ellipse(31.5, 39.5, 10.5, 2.5, red[1])
    for ex, ey, col in [
        (24, 39, red[3]), (27, 40, org[4]), (31, 39, rft[6]), (35, 40, org[4]), (38, 39, red[3]),
        (29, 38, org[5]), (33, 38, org[3]),
        # Faint warm ember bounce light on inner arch ceiling stones
        (25, 22, red[2]), (31, 21, org[2]), (37, 22, red[2]),
        (20, 31, red[2]), (43, 31, red[2]),
    ]:
        c.px(ex, ey, col)

    return c


# ---------------------------------------------------------------------------
# 4. ph-w03-bas-bld (3x2 = 48x32, Class B)
# Massive porous dark volcanic boulder dusted with pale grey volcanic ash.
# ---------------------------------------------------------------------------
def make_bas_bld() -> Canvas:
    c = Canvas(3, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    con = R["concrete"]

    # Main 3/4 rounded-angular basalt boulder mass (x=5..42, y=5..27)
    c.poly([(7, 24), (16, 27), (34, 27), (42, 23), (41, 13), (33, 6), (16, 5), (6, 12)], asp[2])
    # Right/bottom shaded basalt face
    c.poly([(24, 15), (41, 13), (42, 23), (34, 27), (18, 27)], kur[1])
    # Sunlit left-front basalt cheek
    c.poly([(7, 13), (23, 14), (21, 25), (9, 24)], asp[3])

    # Broad 3/4 upper surface dusted with pale grey volcanic ash (y=5..15)
    c.poly([(9, 11), (17, 6), (32, 6), (39, 11), (34, 15), (18, 15), (10, 13)], stn[3])
    c.poly([(12, 10), (18, 7), (30, 7), (35, 10), (31, 13), (19, 13)], con[5])
    c.hline(17, 29, 8, stn[6])

    # Crisp vesicular gas-bubble pores pitted across the dark basalt rock face
    pores = [
        (11, 17), (15, 20), (13, 23), (19, 18), (22, 22),
        (26, 17), (29, 21), (25, 24), (33, 18), (36, 22), (38, 16),
    ]
    for px, py in pores:
        c.rect(px, py, px + 1, py + 1, kur[0])
        c.px(px, py + 2, asp[4] if px < 26 else kur[3])

    # Secondary small ash-dusted basalt cobble at front-left (x=4..12, y=21..27)
    c.ellipse(8.5, 24.5, 4.2, 2.8, kur[2])
    c.ellipse(8.0, 23.5, 3.2, 1.8, stn[4])

    c.outline_mask(kur[0])
    c.shadow_ellipse(25.0, 26.5, 19.5, 4.0, kur[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w03-bas-spr (2x4 = 32x64, Class A)
# Tall twisted spindle of cooled black pahoehoe lava rising sharply from basalt rock.
# ---------------------------------------------------------------------------
def make_bas_spr() -> Canvas:
    c = Canvas(2, 4)
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    stn = R["stone"]
    org = R["orange"]
    red = R["red"]

    # Broad ropy pahoehoe lava base pedestal (y=47..59)
    c.ellipse(16.0, 55.0, 12.5, 4.8, kur[1])
    c.ellipse(15.5, 53.5, 10.8, 4.0, asp[2])
    c.ellipse(15.0, 52.0, 8.8, 3.2, asp[3])

    # Tall helical twisted spindle of glassy cooled pahoehoe lava (y=6..53)
    for y in range(6, 54):
        t = (y - 6) / 47.0
        twist_cx = 16.0 + 1.8 * math.sin(t * 7.2)
        rx = 1.6 + 7.2 * (t ** 1.15) + 0.7 * math.sin(y * 0.85)
        x0 = int(round(twist_cx - rx))
        x1 = int(round(twist_cx + rx))
        rope_fold = ((y + int(round((x0 - 16) * 0.5))) % 4 == 0)
        for x in range(x0, x1 + 1):
            rel = (x - twist_cx) / max(1.0, rx)
            diag_crease = ((x + y) % 5 == 0)
            if diag_crease:
                col = kur[0] if rel > -0.1 else kur[2]
            elif rel < -0.45:
                col = stn[4] if not rope_fold else stl[5]
            elif rel < 0.0:
                col = kur[4]
            elif rel < 0.45:
                col = asp[2]
            else:
                col = kur[1]
            c.px(x, y, col)

    # Small 3/4 cooled hornito vent lip at pinnacle tip (y=5..8)
    c.ellipse(16.0, 6.5, 2.5, 1.5, stn[4])
    c.px(16, 6, kur[0])

    c.outline_mask(kur[0])
    c.shadow_ellipse(17.0, 57.5, 12.8, 4.2, kur[0])

    # Tiny residual cooling ember pinpoints deep in basal pahoehoe folds (AFTER outline)
    for ex, ey, col in [(13, 50, red[3]), (14, 51, org[4]), (19, 53, red[3]), (16, 7, red[3])]:
        c.px(ex, ey, col)

    return c


# ---------------------------------------------------------------------------
# 6. ph-w03-bas-stp (4x2 = 64x32, Class B)
# Broad terraced platform of flat-topped hexagonal basalt blocks.
# ---------------------------------------------------------------------------
def make_bas_stp() -> Canvas:
    c = Canvas(4, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    pav = R["pavement"]

    # Back upper tier of flat interlocking hexagonal basalt columns
    upper_tier = [
        (16, 5, 21, stn[4], stn[5]),
        (25, 4, 21, pav[4], stn[5]),
        (34, 4, 21, stn[4], stn[6]),
        (43, 5, 21, pav[4], stn[5]),
        (20, 8, 24, stn[3], stn[5]),
        (29, 8, 24, stn[4], stn[5]),
        (38, 8, 24, pav[4], pav[5]),
        (48, 8, 23, stn[3], pav[5]),
    ]
    # Front lower stepped terrace of hexagonal columns
    lower_tier = [
        (10, 12, 25, pav[3], pav[5]),
        (16, 14, 27, stn[3], stn[5]),
        (25, 14, 28, pav[4], stn[5]),
        (34, 14, 28, stn[3], pav[5]),
        (43, 14, 27, pav[3], pav[5]),
        (52, 12, 25, stn[2], stn[4]),
    ]
    for cx, ty, by, c_top, c_lip in upper_tier + lower_tier:
        c.hex_column(cx, ty, by, 5, 3, c_top, c_lip, kur[4], asp[2], kur[1], kur[0])

    c.outline_mask(kur[0])
    c.shadow_ellipse(32.0, 27.5, 27.5, 3.8, kur[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w03-bas-scr (3x2 = 48x32, Class B)
# Angular talus heap of fractured basalt blocks and shiny obsidian shards.
# ---------------------------------------------------------------------------
def make_bas_scr() -> Canvas:
    c = Canvas(3, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    gls = R["glass"]
    til = R["tile"]
    ink = R["ink"]
    whi = R["white"]

    # Ground talus bed of dark volcanic gravel
    c.ellipse(24.0, 22.0, 19.5, 6.5, kur[1])
    c.ellipse(23.5, 20.5, 17.0, 5.5, asp[2])

    # Broken angular basalt column chunks (3/4 top + front facets)
    blocks = [
        # (x0, y0, w, h)
        [(8, 17), (15, 14), (20, 17), (19, 23), (10, 24)],
        [(26, 13), (35, 12), (39, 16), (37, 23), (27, 23)],
        [(16, 19), (25, 17), (29, 20), (28, 26), (17, 26)],
    ]
    for pts in blocks:
        c.poly(pts, asp[2])
        # Sunlit 3/4 top fracture plane
        top_pts = [pts[0], pts[1], pts[2], (pts[2][0] - 2, pts[2][1] + 2), (pts[0][0] + 2, pts[0][1] + 2)]
        c.poly(top_pts, stn[3])
        c.line(pts[0][0] + 1, pts[0][1] + 2, pts[2][0] - 2, pts[2][1] + 2, stn[5])
        c.line(pts[0][0], pts[0][1], pts[1][0], pts[1][1], kur[0])

    # Shiny jagged blue-black obsidian glass shards wedged in the talus
    shards = [
        [(18, 8), (23, 17), (15, 18)],
        [(31, 9), (36, 17), (28, 16)],
        [(10, 13), (14, 21), (6, 21)],
        [(37, 15), (43, 22), (35, 23)],
    ]
    for p0, p1, p2 in shards:
        mid_x = (p1[0] + p2[0]) // 2
        c.poly([p0, (mid_x, p1[1]), p2], til[2])
        c.poly([p0, p1, (mid_x, p1[1])], gls[0])
        c.line(p0[0], p0[1], p2[0] + 1, p2[1] - 1, gls[5])
        c.vline(mid_x, p0[1] + 1, p1[1], gls[4])

    c.outline_mask(ink[0])
    c.shadow_ellipse(24.5, 25.5, 20.0, 4.5, kur[0])
    # Razor obsidian specular glints AFTER outline
    for gx, gy in [(18, 10), (31, 11), (10, 15), (38, 17)]:
        c.px(gx, gy, whi[6])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w03-bas-pil (2x3 = 32x48, Class A)
# Leaning bundle of cracked hexagonal volcanic pillars flecked with yellow sulfur.
# ---------------------------------------------------------------------------
def make_bas_pil() -> Canvas:
    c = Canvas(2, 3)
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    yel = R["yellow"]
    rft = R["rooftile"]
    org = R["orange"]

    def leaning_hex(x_top: int, y_top: int, x_bot: int, y_bot: int, rx: int) -> None:
        for y in range(y_top + 4, y_bot + 1):
            t = (y - y_top) / max(1, y_bot - y_top)
            cx = int(round(x_top + (x_bot - x_top) * t))
            c.hline(cx - rx, cx - rx // 2, y, kur[4])
            c.hline(cx - rx // 2, cx + rx // 2, y, asp[2])
            c.hline(cx + rx // 2, cx + rx, y, kur[1])
            c.px(cx - rx, y, kur[0])
            c.px(cx - rx // 2, y, kur[0])
            c.px(cx + rx // 2, y, kur[0])
            c.px(cx + rx, y, kur[0])
        # Tilted 3/4 hexagonal top plane
        c.poly(
            [
                (x_top - rx // 2, y_top),
                (x_top + rx // 2, y_top),
                (x_top + rx, y_top + 2),
                (x_top + rx // 2, y_top + 5),
                (x_top - rx // 2, y_top + 5),
                (x_top - rx, y_top + 2),
            ],
            stn[3],
        )
        c.hline(x_top - rx // 2, x_top + rx // 2, y_top + 4, stn[5])
        c.hline(x_top - rx // 2, x_top + rx // 2, y_top + 5, kur[0])

    # Four leaning hexagonal columns tilting right from left-leaning root
    leaning_hex(14, 7, 10, 41, 5)
    leaning_hex(22, 11, 17, 42, 5)
    leaning_hex(17, 18, 13, 44, 5)
    leaning_hex(24, 25, 21, 43, 4)

    # Transverse fracture cracks across leaning shafts
    c.line(9, 23, 16, 25, kur[0])
    c.line(17, 27, 24, 29, kur[0])

    # Crystalline yellow sulfur crust blooming along joints & base
    sulfur_clusters = [
        (13, 24), (14, 24), (19, 28), (20, 28),
        (16, 18), (17, 17), (10, 39), (11, 40),
        (18, 41), (19, 42), (22, 41),
    ]
    for sx, sy in sulfur_clusters:
        c.rect(sx - 1, sy, sx + 1, sy + 1, yel[3])
        c.px(sx, sy, rft[6])
        c.px(sx - 1, sy, yel[5])
        c.px(sx + 1, sy + 1, org[3])

    c.outline_mask(kur[0])
    c.shadow_ellipse(16.0, 44.0, 12.5, 3.2, kur[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w03-bas-crg (3x2 = 48x32, Class B)
# Domed crust of ropy cooled basalt showing warm orange heat deep inside fissures.
# ---------------------------------------------------------------------------
def make_bas_crg() -> Canvas:
    c = Canvas(3, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    red = R["red"]
    org = R["orange"]
    rft = R["rooftile"]

    # Swollen 3/4 pahoehoe lava tumulus dome (x=4..43, y=6..27)
    cx, cy = 24.0, 19.0
    for y in range(6, 28):
        for x in range(4, 44):
            dx = (x - cx) / 19.5
            dy = (y - cy) / 12.0
            if y > cy:
                dy = (y - cy) / 8.0
            r = math.sqrt(dx * dx + dy * dy)
            if r <= 1.0:
                # Concentric ropy pahoehoe wrinkles
                rope = math.sin(r * 18.0 + math.atan2(dy, dx) * 2.0)
                lit = -dx * 0.6 - dy * 0.7
                if rope < -0.6:
                    col = kur[1]
                elif lit > 0.35:
                    col = stn[3] if rope > 0.2 else kur[4]
                elif lit > -0.15:
                    col = asp[2] if rope > 0.0 else kur[2]
                else:
                    col = kur[1]
                c.px(x, y, col)

    c.outline_mask(kur[0])
    c.shadow_ellipse(24.5, 26.0, 20.0, 4.2, kur[0])

    # Deep jagged tension fissures across the 3/4 dome glowing with molten orange heat (AFTER outline!)
    fissures = [
        [(12, 15), (21, 13), (24, 15), (33, 12), (38, 15)],
        [(24, 15), (23, 21), (26, 25)],
        [(18, 14), (15, 21)],
    ]
    # Dark charred fissure walls first
    for chain in fissures:
        for i in range(len(chain) - 1):
            x0, y0 = chain[i]
            x1, y1 = chain[i + 1]
            c.line(x0, y0 - 1, x1, y1 - 1, red[1])
            c.line(x0, y0 + 1, x1, y1 + 1, red[2])
    # Incandescent magma core inside cracks
    for chain in fissures:
        for i in range(len(chain) - 1):
            x0, y0 = chain[i]
            x1, y1 = chain[i + 1]
            c.line(x0, y0, x1, y1, org[4])
    for hx, hy in [(21, 13), (24, 15), (25, 15), (30, 13), (23, 20)]:
        c.px(hx, hy, rft[6])

    return c


# ---------------------------------------------------------------------------
# 10. ph-w03-bas-pum (2x2 = 32x32, Class B)
# Cluster of pale-grey pitted volcanic pumice rocks resting on dark ash.
# ---------------------------------------------------------------------------
def make_bas_pum() -> Canvas:
    c = Canvas(2, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    con = R["concrete"]
    kin = R["kinari"]
    whi = R["white"]

    # Dark charcoal volcanic ash drift underneath (x=3..28, y=15..28)
    c.ellipse(16.0, 22.0, 12.5, 5.8, kur[1])
    c.ellipse(15.5, 21.0, 10.8, 4.8, asp[1])

    # Three chunky 3/4 frothy pale-grey pumice stones (back-left, large center-right, front-left)
    stones = [
        (11, 15, 5.5, 4.5, con[4], con[6], stn[2]),
        (20, 17, 6.5, 5.5, kin[3], kin[5], con[2]),
        (12, 21, 5.0, 3.8, stn[4], stn[6], con[2]),
    ]
    for sx, sy, rx, ry, c_mid, c_top, c_shd in stones:
        # Front/lower rock body
        c.ellipse(sx, sy + 1, rx, ry, c_shd)
        c.ellipse(sx - 0.3, sy, rx - 0.3, ry - 0.4, c_mid)
        # Clear 3/4 sunlit top plane
        c.ellipse(sx - 0.8, sy - 1.2, rx * 0.78, ry * 0.58, c_top)
        # Frothy micro-vesicular pumice pores
        for py in range(int(sy - ry + 1), int(sy + ry)):
            for px in range(int(sx - rx + 1), int(sx + rx)):
                dx = (px - sx) / rx
                dy = (py - sy) / ry
                if dx * dx + dy * dy < 0.72 and (px * 3 + py * 5) % 7 == 0:
                    c.px(px, py, stn[2])
                    if py + 1 < c.h:
                        c.px(px, py + 1, whi[5])

    c.outline_mask(kur[0])
    c.shadow_ellipse(16.5, 24.5, 12.5, 4.5, kur[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w03-bas-col", 3, 4, "Class A", make_bas_col),
    ("ph-w03-bas-obs", 3, 3, "Class A", make_bas_obs),
    ("ph-w03-bas-arc", 4, 3, "Class A", make_bas_arc),
    ("ph-w03-bas-bld", 3, 2, "Class B", make_bas_bld),
    ("ph-w03-bas-spr", 2, 4, "Class A", make_bas_spr),
    ("ph-w03-bas-stp", 4, 2, "Class B", make_bas_stp),
    ("ph-w03-bas-scr", 3, 2, "Class B", make_bas_scr),
    ("ph-w03-bas-pil", 2, 3, "Class A", make_bas_pil),
    ("ph-w03-bas-crg", 3, 2, "Class B", make_bas_crg),
    ("ph-w03-bas-pum", 2, 2, "Class B", make_bas_pum),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly separated 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 344, 368
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 20, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH03 Volcanic, Fossil & Tar - Batch ph03_b01 Basalt Columns & Obsidian Outcrops (4x QA | prehistoric.json)",
        fill=(238, 236, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 30, 38, 255), outline=(70, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)

        stage_area_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_area_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 44, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(56, 54, 68, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(76, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(76, 72, 92, 255))

        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(list(box4), outline=(98, 94, 118, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        footer_top = y0 + 12 + stage_area_h + 10
        ix = x0 + cell_w - sw - 16
        iy = footer_top + max(0, (68 - sh) // 2)
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap = not (box1[2] < box4[0] or box1[0] > box4[2] or box1[3] < box4[1] or box1[1] > box4[3])
        if overlap:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x sprite box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(42, 40, 52, 255), outline=(102, 96, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w03-", "")
        draw.text((x0 + 14, footer_top + 12), f"{idx + 1}. {short_id}", fill=(242, 240, 248, 255))
        draw.text((x0 + 14, footer_top + 30), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(174, 168, 194, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
