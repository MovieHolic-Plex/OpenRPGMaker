#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH02 batch ph02_b04.

Slug: ph02_jurassic_flora_jungle / Batch: ph02_b04
Title: 백악기 습지·속새 대나무·수련·맹그로브 버팀뿌리 (10)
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
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp {name}")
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 72) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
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

    def outline(self, col: RGBA) -> None:
        orig = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if orig[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and orig[ny, nx] == 255:
                            self.px(x, y, col)
                            break

    def shadow_under(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.px(x, y, col)

    def foliage_lobe(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        ramp: list[RGBA],
        seed: float = 0.0,
    ) -> None:
        x_min = max(0, int(cx - rx - 3))
        x_max = min(self.w - 1, int(cx + rx + 3))
        y_min = max(0, int(cy - ry - 3))
        y_max = min(self.h - 1, int(cy + ry + 3))
        n = len(ramp)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                ang = math.atan2(dy, dx)
                rad = math.hypot(dx, dy)
                jag = (
                    1.0
                    + 0.17 * math.sin(5.0 * ang + seed)
                    + 0.13 * math.cos(8.0 * ang - seed * 1.4)
                    + 0.09 * math.sin(13.0 * ang + seed * 2.1)
                )
                if rad <= jag:
                    if rad > jag - 0.19 and dy > 0.12:
                        idx = 0
                    else:
                        lit = -0.55 * dx - 0.65 * dy + 0.12 * math.sin(x * 1.7 + y * 1.3 + seed)
                        if lit < -0.35:
                            idx = 1
                        elif lit < -0.05:
                            idx = min(2, n - 1)
                        elif lit < 0.25:
                            idx = min(3, n - 1)
                        elif lit < 0.52:
                            idx = min(4, n - 1)
                        else:
                            idx = min(5, n - 1)
                    self.px(x, y, ramp[idx])

    def arch_blade(
        self,
        x0: float,
        y0: float,
        dx_end: float,
        dy_peak: float,
        droop: float,
        steps: int,
        col_hi: RGBA,
        col_mid: RGBA,
        thick: int = 1,
    ) -> None:
        """Draw an arching grass/reed blade from base (x0, y0)."""
        for i in range(steps + 1):
            t = i / max(1, steps)
            x = int(round(x0 + dx_end * t))
            y = int(round(y0 - dy_peak * math.sin(t * math.pi * 0.72) + droop * (t * t)))
            col = col_hi if t > 0.35 else col_mid
            self.px(x, y, col)
            if thick >= 2 and t < 0.7:
                self.px(x + (1 if dx_end >= 0 else -1), y + 1, col_mid)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w02-swp-cal (3x4 = 48x64, Class A)
# 거대 칼라미테스 속새 숲 — Tall segmented prehistoric horsetail reeds with whorled needle rings.
# ---------------------------------------------------------------------------
def make_swp_cal() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    sol = R["soil"]
    yel = R["yellow"]
    cha = R["cha"]

    # Damp swamp hummock & creeping rhizome base (y=51..60)
    c.ellipse(24.0, 56.5, 16.5, 4.2, sol[1])
    c.foliage_lobe(24.0, 55.5, 15.0, 4.0, fol, seed=0.7)
    c.foliage_lobe(14.0, 56.0, 7.5, 3.2, mos, seed=1.9)
    c.foliage_lobe(34.0, 56.0, 7.5, 3.2, mos, seed=3.1)

    def draw_calamites(cx: int, y_top: int, y_bot: int, hw: int, node_step: int, whorl_r: int) -> None:
        # Back half of radiating whorled needle rings
        for ny in range(y_top + 6, y_bot - 5, node_step):
            t_h = (ny - y_top) / max(1, y_bot - y_top)
            wr = int(round(whorl_r * (0.55 + 0.65 * math.sin(t_h * math.pi * 0.85))))
            for ang_d in (200, 225, 250, 290, 315, 340):
                rad = math.radians(ang_d)
                ex = int(round(cx + math.cos(rad) * wr))
                ey = int(round(ny + math.sin(rad) * (wr * 0.42)))
                c.line(cx, ny, ex, ey, fol[2] if ang_d > 270 else grn[3])

        # Ribbed segmented trunk
        for y in range(y_top + 4, y_bot + 1):
            is_node = (y - y_top) % node_step == 0
            for x in range(cx - hw, cx + hw + 1):
                if is_node:
                    c.px(x, y, fol[0] if x >= cx else mid[1])
                else:
                    if x == cx - hw:
                        c.px(x, y, mid[5])
                    elif x < cx:
                        c.px(x, y, grn[4])
                    elif x == cx:
                        c.px(x, y, grn[3])
                    else:
                        c.px(x, y, fol[2])

        # Conical golden-ochre spore strobilus tip at apex
        for dy in range(5):
            sw = max(0, (4 - dy) // 2)
            for sx in range(cx - sw, cx + sw + 1):
                c.px(sx, y_top + dy, yel[4] if sx <= cx else cha[4])

        # Front sweeping whorled needle rings curving outward and slightly down
        for ny in range(y_top + 6, y_bot - 5, node_step):
            t_h = (ny - y_top) / max(1, y_bot - y_top)
            wr = int(round(whorl_r * (0.55 + 0.65 * math.sin(t_h * math.pi * 0.85))))
            for ang_d in (165, 145, 120, 60, 35, 15):
                rad = math.radians(ang_d)
                ex = int(round(cx + math.cos(rad) * wr))
                ey = int(round(ny + math.sin(rad) * (wr * 0.48) + 1))
                col_n = grn[5] if ang_d > 90 else fol[4]
                c.line(cx + (-hw if ang_d > 90 else hw), ny, ex, ey, col_n)
                c.px(ex, ey, mid[6] if ang_d > 90 else grn[4])

    # 5 clustered Calamites stalks (back-to-front depth order)
    draw_calamites(18, 13, 55, 1, 6, 7)   # back-left slender stalk
    draw_calamites(31, 15, 55, 1, 6, 7)   # back-right slender stalk
    draw_calamites(11, 25, 56, 1, 5, 6)   # outer-left young shoot
    draw_calamites(37, 27, 56, 1, 5, 6)   # outer-right young shoot
    draw_calamites(24, 5, 57, 2, 6, 10)   # central giant hero Calamites

    c.outline(fol[0])
    c.shadow_under(24.5, 59.5, 17.5, 3.0, fol[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w02-swp-mng (4x4 = 64x64, Class A)
# 버팀뿌리 태고 맹그로브 나무 — Arching stilt-rooted swamp tree with multi-lobed canopy.
# ---------------------------------------------------------------------------
def make_swp_mng() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    wod = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    tel = R["teal"]

    # Murky swamp water/mud pads under outer stilt-root feet (y=53..60)
    c.ellipse(32.0, 56.5, 23.0, 4.2, tel[0])
    c.ellipse(32.0, 56.0, 19.0, 3.2, fol[1])

    def draw_arch_root(x_top: int, y_top: int, x_mid: int, y_mid: int, x_bot: int, y_bot: int, thick: int, front: bool) -> None:
        steps = 24
        for i in range(steps + 1):
            t = i / steps
            omt = 1.0 - t
            px_f = omt * omt * x_top + 2 * omt * t * x_mid + t * t * x_bot
            py_f = omt * omt * y_top + 2 * omt * t * y_mid + t * t * y_bot
            ix, iy = int(round(px_f)), int(round(py_f))
            c_hi = ced[4] if front else wod[3]
            c_sh = wod[2] if front else dwd[2]
            c.px(ix, iy, c_hi)
            c.px(ix + 1, iy, c_sh)
            if thick >= 2:
                c.px(ix, iy + 1, c_sh)
                if front:
                    c.px(ix - 1, iy, ced[5])

    # Back tier of arching stilt roots
    draw_arch_root(29, 36, 17, 40, 13, 55, 1, False)
    draw_arch_root(35, 36, 47, 40, 51, 55, 1, False)
    draw_arch_root(31, 38, 25, 46, 24, 56, 1, False)
    draw_arch_root(33, 38, 39, 46, 40, 56, 1, False)

    # Central gnarled trunk & forked main boughs (y=23..42)
    for y in range(25, 42):
        hw = 4 if y < 34 else 3
        cx_t = 32 + int(round(math.sin(y * 0.25)))
        for x in range(cx_t - hw, cx_t + hw + 1):
            col = ced[4] if x < cx_t - 1 else (wod[3] if x <= cx_t + 1 else dwd[2])
            if (x + y) % 4 == 0:
                col = dwd[1] if x > cx_t else wod[2]
            c.px(x, y, col)
    # Spreading upper boughs into canopy
    c.line(30, 28, 17, 19, wod[3])
    c.line(31, 28, 18, 20, dwd[2])
    c.line(34, 28, 47, 19, wod[2])
    c.line(33, 28, 46, 20, dwd[1])

    # Front tier of dramatic spider-like arching prop roots (leaving open gaps between roots!)
    draw_arch_root(29, 34, 12, 37, 9, 56, 2, True)
    draw_arch_root(30, 36, 19, 43, 18, 58, 2, True)
    draw_arch_root(32, 39, 29, 48, 29, 58, 2, True)
    draw_arch_root(34, 37, 44, 43, 45, 58, 2, True)
    draw_arch_root(35, 34, 52, 37, 55, 56, 2, True)

    # Lush multi-lobed clustered mangrove foliage canopy (11 overlapping scalloped puffs — NO smooth oval!)
    # Back shadowed canopy layer
    c.foliage_lobe(16.0, 21.0, 10.5, 7.0, fol, seed=0.4)
    c.foliage_lobe(48.0, 21.5, 10.5, 7.0, fol, seed=1.3)
    c.foliage_lobe(32.0, 12.0, 13.0, 7.5, fol, seed=2.2)
    # Mid-tier overlapping bough clusters
    c.foliage_lobe(21.0, 15.0, 10.5, 6.8, grn, seed=3.1)
    c.foliage_lobe(43.0, 15.5, 10.5, 6.8, fol, seed=4.0)
    c.foliage_lobe(11.5, 24.0, 7.5, 5.2, grn, seed=4.8)
    c.foliage_lobe(52.5, 24.5, 7.5, 5.2, mid, seed=5.5)
    # Front-crown sunlit clusters with deep crevices between them
    c.foliage_lobe(26.0, 23.0, 9.5, 6.0, fol, seed=6.2)
    c.foliage_lobe(38.5, 23.5, 9.5, 6.0, fol, seed=0.9)
    c.foliage_lobe(31.0, 16.5, 9.5, 6.0, grn, seed=2.7)
    c.foliage_lobe(22.5, 11.5, 7.5, 4.8, grn, seed=1.6)

    # Deep dark inter-bough crevices so every cluster reads distinctly
    for (x0, y0, x1, y1) in (
        (17, 22, 22, 25), (29, 20, 34, 24), (41, 21, 46, 25),
        (21, 15, 25, 18), (37, 15, 41, 18),
    ):
        c.line(x0, y0, x1, y1, fol[0])

    # Hanging aerial roots & pale swamp moss drapes from lower boughs
    for hx, hy0, hy1 in ((13, 28, 35), (22, 28, 34), (42, 28, 35), (51, 28, 34)):
        c.vline(hx, hy0, hy1, mos[3])
        c.px(hx, hy1, mos[5])

    # Moss cuffs on stilt root knees
    for mx, my in ((9, 55), (18, 57), (29, 57), (45, 57), (55, 55)):
        c.px(mx, my, mos[3])
        c.px(mx + 1, my, fol[3])

    c.outline(fol[0])
    c.shadow_under(32.5, 59.0, 24.5, 3.0, fol[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w02-swp-cat (2x3 = 32x48, Class A)
# 거대 늪지 부들 갈대덤불 — Dense stand of tall marsh reeds crowned with brown cattail spikes.
# ---------------------------------------------------------------------------
def make_swp_cat() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]

    # Marsh mud & moss basal clump (y=38..45)
    c.foliage_lobe(16.0, 41.5, 10.5, 3.8, fol, seed=1.2)
    c.foliage_lobe(12.0, 42.0, 6.0, 2.8, mos, seed=2.5)
    c.foliage_lobe(20.5, 42.0, 6.0, 2.8, mos, seed=3.4)

    # Dense fanning stand of tall sword-like reed blades (back & mid layers)
    blades = [
        (14, 41, -10, 24, 6, 20, fol[3], fol[2]),
        (18, 41, 10, 23, 6, 20, fol[3], fol[1]),
        (12, 42, -9, 17, 5, 16, grn[4], fol[2]),
        (20, 42, 9, 16, 5, 16, grn[3], fol[2]),
        (15, 41, -6, 30, 4, 24, grn[4], grn[2]),
        (17, 41, 7, 29, 4, 24, mid[5], fol[2]),
        (16, 41, -2, 33, 2, 26, grn[5], grn[3]),
        (13, 42, -11, 12, 5, 13, grn[4], fol[2]),
        (19, 42, 11, 12, 5, 13, fol[4], fol[2]),
    ]
    for x0, y0, dxe, dyp, drp, stp, chi, cmd in blades:
        c.arch_blade(x0, y0, dxe, dyp, drp, stp, chi, cmd, thick=2)

    # 5 stiff cattail culms + dark velvety brown cylindrical cattail spikes
    cattails = [
        (15, 10, 18, 41),  # tall hero center-left spike
        (19, 13, 21, 41),  # tall center-right spike
        (10, 17, 24, 41),  # left spike
        (23, 19, 26, 41),  # right spike
        (16, 22, 29, 42),  # shorter front-center spike
    ]
    for cx_s, sp_top, sp_bot, stem_bot in cattails:
        # Stiff emerald culm stalk + pale golden top staminate tip
        c.vline(cx_s, sp_bot, stem_bot, grn[3])
        c.vline(cx_s, sp_top - 4, sp_top, yel[4])
        c.px(cx_s, sp_top - 4, crm[5])
        # Velvety cylindrical dark-brown cattail head
        for sy in range(sp_top, sp_bot + 1):
            cap_round = 0 if (sy == sp_top or sy == sp_bot) else 1
            for dx in range(-1 - cap_round, 2):
                if dx < 0:
                    col = cha[4] if dx == -1 else cha[5]
                elif dx == 0:
                    col = wod[2]
                else:
                    col = dwd[1]
                c.px(cx_s + dx, sy, col)

    # Foreground crossing emerald blades in front of lower stalks
    c.arch_blade(15, 43, -8, 15, 4, 15, grn[5], grn[3], thick=1)
    c.arch_blade(17, 43, 8, 14, 4, 15, fol[5], fol[3], thick=1)

    c.outline(fol[0])
    c.shadow_under(16.5, 45.0, 11.5, 2.2, fol[0])

    # Tiny wind-loosened cottony cattail fluff pips AFTER outline
    for fx, fy in ((13, 12), (12, 11), (21, 15), (25, 20)):
        c.px(fx, fy, crm[6])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w02-swp-pad (3x2 = 48x32, Class B, decal: true)
# 거대 빅토리아 원시 수련잎 — Broad upturned-rim giant lily pads floating with pale pink blossom.
# ---------------------------------------------------------------------------
def make_swp_pad() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat water-surface decal!)
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mpl = R["maple"]
    pnk = R["pink"]
    crm = R["cream"]
    yel = R["yellow"]
    tel = R["teal"]

    def draw_victoria_pad(cx: float, cy: float, rx: float, ry: float, notch_ang: float) -> None:
        # Outer dark reddish-emerald submerged rim wall (upturned Victoria pie-crust wall)
        c.ellipse(cx, cy + 1.0, rx, ry, mpl[1])
        c.ellipse(cx, cy, rx, ry, fol[2])
        # Inner flat floating pad plate
        c.ellipse(cx, cy - 0.3, rx - 1.5, ry - 1.2, grn[3])
        c.ellipse(cx - 0.5, cy - 0.5, rx - 2.6, ry - 2.0, grn[4])
        # Radiating prehistoric leaf ribs from pad hub
        for deg in range(0, 360, 40):
            if abs(((deg - notch_ang + 180) % 360) - 180) < 22:
                continue
            rad = math.radians(deg)
            ex = int(round(cx + math.cos(rad) * (rx - 2.0)))
            ey = int(round(cy + math.sin(rad) * (ry - 1.6)))
            c.line(int(round(cx)), int(round(cy)), ex, ey, mid[5] if deg > 150 else fol[3])
        # Crisp sunlit upturned top-front rim lip
        for i in range(60):
            ang = 2.0 * math.pi * i / 60
            deg = math.degrees(ang) % 360
            if abs(((deg - notch_ang + 180) % 360) - 180) < 16:
                continue
            rx_p = int(round(cx + rx * math.cos(ang)))
            ry_p = int(round(cy - 0.6 + ry * math.sin(ang)))
            c.px(rx_p, ry_p, grn[5] if math.sin(ang) > -0.2 else mid[5])
        # Carve out V-shaped sinus cleft notch
        nrad = math.radians(notch_ang)
        nx1 = cx + math.cos(nrad - 0.24) * (rx + 2)
        ny1 = cy + math.sin(nrad - 0.24) * (ry + 2)
        nx2 = cx + math.cos(nrad + 0.24) * (rx + 2)
        ny2 = cy + math.sin(nrad + 0.24) * (ry + 2)
        for y in range(max(0, int(cy - ry - 2)), min(c.h, int(cy + ry + 3))):
            for x in range(max(0, int(cx - rx - 2)), min(c.w, int(cx + rx + 3))):
                # Point-in-triangle check for notch cut
                px_c, py_c = cx + math.cos(nrad) * 2.5, cy + math.sin(nrad) * 1.8
                d1 = (x - nx1) * (py_c - ny1) - (y - ny1) * (px_c - nx1)
                d2 = (x - nx2) * (ny1 - ny2) - (y - ny2) * (nx1 - nx2)
                d3 = (x - px_c) * (ny2 - py_c) - (y - py_c) * (nx2 - px_c)
                has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
                has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
                if not (has_neg and has_pos):
                    c.px(x, y, None)

    # 1) Upper-right smaller floating pad
    draw_victoria_pad(30.0, 9.5, 7.2, 4.4, 320)
    # 2) Lower-right medium floating pad
    draw_victoria_pad(36.0, 19.5, 9.2, 5.8, 35)
    # 3) Main hero giant Victoria pad on left-center
    draw_victoria_pad(17.5, 17.5, 13.5, 8.2, 205)

    # Pale pink prehistoric multi-petaled water-lily blossom nestled between pads (cx=28, cy=16)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        px_p = 28.0 + math.cos(rad) * 3.4
        py_p = 16.0 + math.sin(rad) * 2.3
        c.ellipse(px_p, py_p, 2.0, 1.4, pnk[3] if math.sin(rad) > 0 else pnk[4])
    for deg in range(22, 360, 60):
        rad = math.radians(deg)
        px_p = 28.0 + math.cos(rad) * 2.0
        py_p = 15.8 + math.sin(rad) * 1.4
        c.ellipse(px_p, py_p, 1.4, 1.0, crm[5])
    c.ellipse(28.0, 15.8, 1.5, 1.1, yel[4])
    c.px(28, 15, yel[5])

    # Crisp water-contact rim outline (no drop shadow since decal=True)
    c.outline(tel[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w02-swp-mos (3x2 = 48x32, Class B)
# 이끼 덮인 늪지 진흙 둔덕 — Soggy hummock of dark peat mud blanketed in emerald cushion moss.
# ---------------------------------------------------------------------------
def make_swp_mos() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    sol = R["soil"]
    dwd = R["darkwood"]
    crm = R["cream"]
    yel = R["yellow"]

    # Soggy dark peat mud mound lower elevation (y=17..28, x=4..43)
    c.ellipse(24.0, 22.5, 19.5, 5.8, dwd[1])
    c.ellipse(16.0, 22.0, 11.5, 5.2, sol[1])
    c.ellipse(32.0, 22.5, 11.0, 5.0, sol[0])
    # Mud clods & wet vertical peat drips along front face
    for mx in range(8, 40, 4):
        c.vline(mx, 21, 26, dwd[0] if mx % 8 == 0 else sol[2])
        c.px(mx + 1, 25, sol[3])

    # Multi-lobed billowy emerald cushion-moss blanket draped over top & shoulders
    c.foliage_lobe(14.5, 16.5, 9.5, 5.8, fol, seed=0.6)
    c.foliage_lobe(33.5, 17.5, 9.2, 5.5, fol, seed=1.8)
    c.foliage_lobe(23.5, 13.5, 10.5, 6.2, grn, seed=2.9)
    c.foliage_lobe(18.5, 18.0, 7.8, 4.6, mos, seed=4.1)
    c.foliage_lobe(29.0, 18.5, 7.5, 4.5, fol, seed=5.0)
    c.foliage_lobe(23.0, 12.0, 6.8, 4.0, grn, seed=1.2)

    # Inter-cushion shadow creases
    c.line(18, 14, 21, 18, fol[0])
    c.line(29, 15, 26, 19, fol[0])

    # Tiny coiled fern fiddleheads & two little bog mushrooms sprouting from hummock
    # Left fiddlehead curl
    c.vline(12, 8, 12, grn[4])
    c.rect(10, 7, 11, 8, grn[5])
    # Right fiddlehead curl
    c.vline(35, 10, 14, grn[3])
    c.rect(36, 9, 37, 10, mos[4])
    # Tiny cream bog pin-mushrooms
    c.vline(27, 9, 12, crm[3])
    c.hline(26, 28, 8, yel[4])
    c.px(27, 7, crm[5])

    c.outline(dwd[0])
    c.shadow_under(24.5, 28.2, 19.8, 2.8, fol[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w02-swp-lep (3x5 = 48x80, Class A)
# 인목 비늘줄기 고대 석송수 — Diamond-barked Carboniferous scale-tree with forked mossy crowns.
# ---------------------------------------------------------------------------
def make_swp_lep() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]

    # Cross-shaped Stigmaria root base & mossy swamp floor (y=67..76)
    c.foliage_lobe(24.0, 73.0, 15.5, 3.8, fol, seed=1.1)
    c.polygon([(7, 75), (18, 67), (30, 67), (41, 75), (36, 76), (24, 73), (12, 76)], wod[2])
    c.line(9, 74, 19, 68, ced[4])
    c.line(39, 74, 29, 68, dwd[2])
    c.foliage_lobe(15.0, 73.5, 5.5, 2.5, mos, seed=2.4)
    c.foliage_lobe(33.0, 73.5, 5.5, 2.5, mos, seed=3.7)

    # Tall columnar Lepidodendron trunk (y=29..69, x=19..28) with diamond leaf-scar scale lattice!
    for y in range(29, 70):
        t = (y - 29) / 40.0
        hw = int(round(3.6 + 2.2 * (t ** 1.4)))
        for x in range(24 - hw, 24 + hw + 1):
            nx = (x - 24.0) / max(1.0, float(hw))
            # Interlocking diagonal diamond lattice pattern
            diag = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
            center_dot = ((x + y) % 4 == 2) and ((x - y) % 4 == 2)
            if diag:
                col = dwd[1] if nx > 0 else wod[2]
            elif center_dot:
                col = mos[3] if nx < 0.2 else ced[3]
            else:
                col = ced[4] if nx < -0.15 else (ced[3] if nx < 0.35 else wod[2])
            c.px(x, y, col)

    # Dichotomous Y-forking branches at top of trunk (y=16..31)
    for step in range(13):
        # Left main fork -> (13, 19)
        lx = int(round(22 - step * 0.75))
        ly = 30 - step
        c.rect(lx - 1, ly, lx + 1, ly + 1, ced[3])
        c.px(lx - 1, ly, ced[4])
        # Right main fork -> (35, 19)
        rx_b = int(round(26 + step * 0.75))
        ry_b = 30 - step
        c.rect(rx_b - 1, ry_b, rx_b + 1, ry_b + 1, wod[2])
        # Center-upper fork -> (24, 13)
        cy_b = 29 - int(round(step * 1.25))
        c.rect(23, cy_b, 25, cy_b + 1, ced[3])

    # Bristling multi-lobed lycopod needle plume crowns on each forked branch tip!
    crowns = [
        (24.0, 10.5, 9.5, 6.2, fol, 0.5),   # upper-center crown
        (13.0, 18.0, 9.0, 6.0, grn, 1.7),   # left fork crown
        (35.0, 18.5, 9.0, 6.0, fol, 2.8),   # right fork crown
        (19.0, 14.5, 7.5, 5.2, grn, 3.9),   # upper-left sub-fork
        (29.5, 15.0, 7.5, 5.2, mid, 4.6),   # upper-right sub-fork
        (24.0, 20.5, 7.0, 4.8, fol, 5.4),   # central bridge plume
    ]
    for cx_c, cy_c, rx_c, ry_c, rmp, sd in crowns:
        c.foliage_lobe(cx_c, cy_c, rx_c, ry_c, rmp, seed=sd)

    # Spiky lycopod needle tufts bristling outward from plume edges
    for bx, by, dx, dy in (
        (6, 17, -2, -1), (5, 20, -2, 1), (41, 17, 2, -1), (42, 20, 2, 1),
        (17, 6, -1, -2), (24, 4, 0, -2), (31, 6, 1, -2),
    ):
        c.line(bx, by, bx + dx, by + dy, grn[4] if dx <= 0 else fol[3])

    # Hanging golden-brown Lepidostrobus spore cones dangling under fork tips!
    for cx_cone, cy_cone in ((9, 23), (17, 24), (31, 24), (39, 23), (24, 25)):
        c.rect(cx_cone, cy_cone, cx_cone + 1, cy_cone + 4, cha[4])
        c.vline(cx_cone, cy_cone, cy_cone + 3, yel[4])
        c.px(cx_cone + 1, cy_cone + 4, cha[2])

    c.outline(dwd[0])
    c.shadow_under(24.5, 76.5, 18.0, 2.5, fol[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w02-swp-kne (2x2 = 32x32, Class B)
# 늪지 침엽수 호흡뿌리 군락 — Cluster of knobby conical wooden cypress knees from dark mire.
# ---------------------------------------------------------------------------
def make_swp_kne() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    sol = R["soil"]
    mos = R["moss"]
    fol = R["foliage"]
    tel = R["teal"]

    # Dark glistening swamp mire puddle & peat mud base (y=20..28)
    c.ellipse(16.0, 24.5, 13.0, 4.5, tel[0])
    c.ellipse(16.0, 24.0, 11.5, 3.8, sol[0])
    c.foliage_lobe(16.0, 25.0, 10.5, 3.2, fol, seed=1.4)

    def draw_knee(cx: int, y_top: int, y_bot: int, base_hw: float) -> None:
        h = max(1, y_bot - y_top)
        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / h
            # Conical knobby taper with slight organic wobble
            hw = max(0.8, base_hw * (0.32 + 0.72 * (t ** 0.85)))
            x0 = int(round(cx - hw))
            x1 = int(round(cx + hw))
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(1.0, hw)
                if y <= y_top + 1:
                    col = ced[5] if nx <= 0 else ced[3]
                elif nx < -0.35:
                    col = ced[4]
                elif nx < 0.15:
                    col = wod[4]
                elif nx < 0.55:
                    col = wod[2]
                else:
                    col = dwd[2]
                # Vertical fibrous bark furrows
                if y > y_top + 2 and (x + cx) % 2 == 0 and abs(nx) < 0.5:
                    col = wod[3] if nx < 0 else dwd[1]
                c.px(x, y, col)
        # Damp moss waterline skirt around knee base
        c.hline(int(cx - base_hw), int(cx + base_hw), y_bot, mos[3])
        c.px(int(cx - base_hw + 1), y_bot - 1, mos[4])

    # 6 knobby conical cypress knees arranged in 3/4 depth order
    draw_knee(12, 10, 23, 2.6)  # tall back-left knee
    draw_knee(21, 11, 23, 2.5)  # tall back-right knee
    draw_knee(7, 16, 25, 2.2)   # outer-left knee
    draw_knee(25, 17, 25, 2.1)  # outer-right knee
    draw_knee(16, 7, 26, 3.2)   # central hero cypress knee
    draw_knee(11, 19, 27, 2.0)  # short front-left knee

    c.outline(dwd[0])
    c.shadow_under(16.5, 28.5, 13.0, 2.2, fol[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w02-swp-rsh (2x2 = 32x32, Class B)
# 습지 골풀·수초 다발 — Splayed clumps of bright emerald sedge grass and marsh reeds.
# ---------------------------------------------------------------------------
def make_swp_rsh() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mos = R["moss"]
    sol = R["soil"]
    stw = R["straw"]
    yel = R["yellow"]

    # Twin muddy root tussocks at base (y=23..28)
    c.ellipse(16.0, 26.0, 10.0, 2.8, sol[1])
    c.foliage_lobe(13.0, 25.0, 5.5, 2.8, fol, seed=0.8)
    c.foliage_lobe(19.5, 25.5, 5.5, 2.8, mos, seed=2.1)

    # Back darker splayed sedge & rush blades
    back_blades = [
        (14, 25, -10, 14, 5, 15, fol[3], fol[1]),
        (18, 25, 10, 14, 5, 15, fol[3], fol[1]),
        (15, 25, -6, 18, 3, 17, fol[4], fol[2]),
        (17, 25, 6, 18, 3, 17, fol[4], fol[2]),
        (13, 26, -11, 9, 4, 12, fol[3], fol[1]),
        (19, 26, 11, 9, 4, 12, fol[3], fol[1]),
    ]
    for x0, y0, dxe, dyp, drp, stp, chi, cmd in back_blades:
        c.arch_blade(x0, y0, dxe, dyp, drp, stp, chi, cmd, thick=2)

    # Bright emerald & lime-teal foreground sedge blades
    front_blades = [
        (16, 25, -1, 20, 1, 18, grn[5], grn[3]),
        (15, 25, -4, 19, 2, 18, lwn[5], grn[3]),
        (17, 25, 4, 18, 2, 17, grn[4], fol[3]),
        (13, 25, -8, 15, 4, 15, grn[5], grn[3]),
        (19, 25, 8, 15, 4, 15, lwn[5], fol[3]),
        (12, 26, -10, 11, 5, 13, grn[4], grn[2]),
        (20, 26, 10, 10, 5, 13, fol[5], fol[3]),
        (15, 26, -5, 12, 3, 12, grn[5], grn[3]),
        (17, 26, 5, 11, 3, 12, lwn[5], lwn[3]),
    ]
    for x0, y0, dxe, dyp, drp, stp, chi, cmd in front_blades:
        c.arch_blade(x0, y0, dxe, dyp, drp, stp, chi, cmd, thick=1)

    c.outline(fol[0])
    c.shadow_under(16.5, 28.5, 11.0, 2.0, fol[0])

    # Golden-straw sedge seed heads at select rush tips AFTER outline
    for sx, sy in ((11, 8), (15, 6), (20, 8), (24, 12)):
        c.px(sx, sy, yel[4])
        c.px(sx, sy + 1, stw[3])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w02-swp-bog (3x2 = 48x32, Class B, decal: true)
# 기포 올라오는 늪지 진흙 구덩이 — Murky olive-teal bog puddle with pale methane bubbles.
# ---------------------------------------------------------------------------
def make_swp_bog() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat sunken ground/water decal!)
    sol = R["soil"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    tel = R["teal"]
    mid = R["midori"]
    mos = R["moss"]
    gls = R["glass"]
    crm = R["cream"]

    # Irregular multi-lobed muddy peat rim bank
    c.ellipse(24.0, 16.5, 19.8, 10.2, sol[1])
    c.ellipse(13.5, 17.5, 10.5, 7.5, sol[1])
    c.ellipse(34.5, 16.0, 10.5, 7.5, sol[2])
    c.foliage_lobe(10.0, 12.0, 4.8, 3.0, mos, seed=0.9)
    c.foliage_lobe(38.0, 21.5, 5.0, 3.0, fol, seed=2.2)

    # 3/4 sunken inner north mud wall (visible along upper edge of pit)
    c.ellipse(24.0, 16.2, 17.2, 8.2, dwd[1])
    c.ellipse(14.5, 17.2, 8.5, 5.6, dwd[1])
    c.ellipse(33.5, 15.8, 8.5, 5.6, sol[0])

    # Murky olive-teal bog water surface shifted 2px down to expose 3/4 north bank wall!
    c.ellipse(24.0, 17.6, 16.6, 7.0, fol[0])
    c.ellipse(14.5, 18.2, 8.0, 4.8, tel[0])
    c.ellipse(33.5, 17.2, 8.0, 4.8, tel[1])
    c.ellipse(23.5, 17.8, 13.5, 5.4, mid[2])
    c.ellipse(22.5, 17.8, 9.5, 3.6, tel[2])

    # Concentric methane ripple rings & floating duckweed/reed bits
    c.ellipse_ring(19.0, 17.5, 5.5, 2.3, tel[3], steps=36)
    c.ellipse_ring(30.5, 18.0, 4.2, 1.8, mid[4], steps=28)
    for rx_f, ry_f in ((11, 19), (12, 19), (35, 15), (36, 16), (25, 21), (26, 21)):
        c.px(rx_f, ry_f, mos[4])

    # Tiny marsh reed shoots on rim
    c.line(8, 15, 6, 10, fol[4])
    c.line(9, 15, 9, 11, mos[4])
    c.line(40, 18, 42, 13, fol[3])

    # Flat decal outline
    c.outline(dwd[0])

    # Translucent pale methane bubbles rising on bog surface AFTER outline
    # Large hero bubble (19, 17)
    c.rect(18, 16, 20, 18, tel[4])
    c.px(18, 16, crm[6])
    c.px(19, 16, gls[6])
    c.px(20, 18, tel[2])
    # Medium bubble (30, 17)
    c.rect(30, 17, 31, 18, tel[4])
    c.px(30, 17, gls[6])
    # Small popping bubbles
    c.px(24, 15, gls[5])
    c.px(14, 18, tel[5])
    c.px(34, 18, tel[4])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w02-swp-log (3x2 = 48x32, Class B)
# 늪에 반쯤 잠긴 이끼 통나무 — Waterlogged mossy trunk protruding from dark mud with fungi.
# ---------------------------------------------------------------------------
def make_swp_log() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    sol = R["soil"]
    tel = R["teal"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    org = R["orange"]
    crm = R["cream"]

    # Murky mud & waterlogged ripple collar around submerged base (y=19..27)
    c.ellipse(25.0, 23.5, 19.5, 4.8, tel[0])
    c.ellipse(25.0, 23.0, 17.5, 3.8, sol[0])
    c.hline(8, 41, 25, tel[2])
    c.hline(12, 38, 26, mos[2])

    # Angled half-submerged ancient tree trunk (tilted up on left x=6..42, y=10..24)
    for x in range(7, 42):
        t = (x - 7) / 34.0
        cy_l = 15.0 + t * 5.2
        ry_l = 5.4 - t * 1.4
        y_top = int(round(cy_l - ry_l))
        y_bot = min(24, int(round(cy_l + ry_l)))
        for y in range(y_top, y_bot + 1):
            ny = (y - cy_l) / max(1.0, ry_l)
            if ny < -0.45:
                col = wod[4]
            elif ny < 0.05:
                col = wod[3]
            elif ny < 0.45:
                col = wod[2]
            else:
                col = dwd[1]
            # Waterlogged bark grain streaks
            if (x + y * 3) % 6 == 0:
                col = dwd[2] if ny < 0 else dwd[0]
            c.px(x, y, col)

    # Raised left hollow splintered log end (cx=7.5, cy=15)
    c.ellipse(7.5, 15.0, 3.2, 5.2, ced[3])
    c.ellipse(7.5, 15.2, 2.0, 3.6, dwd[0])
    c.px(6, 11, ced[5])
    c.px(5, 14, ced[4])

    # Lush emerald moss saddle & tiny fern sprouts blanketing upper spine of log
    c.foliage_lobe(17.0, 12.0, 6.5, 3.4, mos, seed=0.7)
    c.foliage_lobe(25.5, 14.0, 7.0, 3.5, fol, seed=1.9)
    c.foliage_lobe(33.5, 16.5, 5.0, 2.8, grn, seed=3.1)
    # Tiny twin-leaf fern shoots sprouting on mossy back
    c.line(17, 10, 15, 7, grn[4])
    c.line(17, 10, 19, 7, grn[5])
    c.px(14, 7, grn[5])
    c.px(20, 7, fol[5])
    c.line(27, 12, 28, 9, grn[4])
    c.px(29, 9, grn[5])

    # Bracket shelf fungi clinging to front flank of log
    for bx, by in ((14, 17), (21, 19), (29, 20)):
        c.ellipse(bx, by, 2.6, 1.2, crm[5])
        c.ellipse(bx, by - 0.2, 1.9, 0.9, org[4])

    c.outline(dwd[0])
    c.shadow_under(25.5, 27.5, 19.0, 2.2, fol[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w02-swp-cal", 3, 4, "Class A", make_swp_cal),
    ("ph-w02-swp-mng", 4, 4, "Class A", make_swp_mng),
    ("ph-w02-swp-cat", 2, 3, "Class A", make_swp_cat),
    ("ph-w02-swp-pad", 3, 2, "Class B (decal)", make_swp_pad),
    ("ph-w02-swp-mos", 3, 2, "Class B", make_swp_mos),
    ("ph-w02-swp-lep", 3, 5, "Class A", make_swp_lep),
    ("ph-w02-swp-kne", 2, 2, "Class B", make_swp_kne),
    ("ph-w02-swp-rsh", 2, 2, "Class B", make_swp_rsh),
    ("ph-w02-swp-bog", 3, 2, "Class B (decal)", make_swp_bog),
    ("ph-w02-swp-log", 3, 2, "Class B", make_swp_log),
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
        if rgb in allowed_rgbs:
            continue
        raise ValueError(f"{name}: off-palette RGB {rgb}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly separated 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 340, 444
    stage_area_h = 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH02 Jurassic Flora & Jungle - Batch ph02_b04 Cretaceous Wetlands, Calamites, Lily Pads & Mangrove (4x QA | prehistoric.json)",
        fill=(228, 238, 234, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(26, 34, 38, 255), outline=(54, 72, 76, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (stage_area_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 48, 52, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(46, 58, 62, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(62, 78, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(62, 78, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(82, 106, 112, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap = not (box1[2] < box4[0] or box4[2] < box1[0] or box1[3] < box4[1] or box4[3] < box1[1])
        if overlap:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x sprite box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 50, 255), outline=(88, 112, 118, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(235, 244, 240, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(152, 176, 172, 255))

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
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
