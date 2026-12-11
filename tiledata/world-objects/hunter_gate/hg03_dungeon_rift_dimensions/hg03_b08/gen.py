#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG03 batch hg03_b08.

World: hunter_gate
Wave: hg03_dungeon_rift_dimensions / Batch: hg03_b08
Title: 그림자 군주·네크로맨서 영지 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top plane + front elevation,
             top-left directional lighting; Class D decal lies flat and walkable on ground).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette  # noqa: E402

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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            dy_t = y - y0
            dy_b = y1 - y
            ins = max(0, cut - min(dy_t, dy_b))
            self.hline(x0 + ins, x1 - ins, y, col)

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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        thickness: float,
        col: RGBA,
    ) -> None:
        x_min = max(0, int(cx - rx - 2))
        x_max = min(self.w - 1, int(cx + rx + 2))
        y_min = max(0, int(cy - ry - 2))
        y_max = min(self.h - 1, int(cy + ry + 2))
        in_rx = max(0.2, rx - thickness)
        in_ry = max(0.2, ry - thickness * (ry / max(rx, 1.0)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                d_out = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                d_in = ((x - cx) / in_rx) ** 2 + ((y - cy) / in_ry) ** 2
                if d_out <= 1.0 and d_in >= 1.0:
                    self.px(x, y, col)

    def polygon(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    x_int = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                    xs.append(x_int)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[j])), int(round(xs[j + 1])), y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def outline_silhouette(self, col: RGBA) -> None:
        h, w = self.h, self.w
        snap = self.buf[:, :, 3].copy()
        for y in range(h):
            for x in range(w):
                if snap[y, x] == 0:
                    continue
                if (
                    x == 0
                    or x == w - 1
                    or y == 0
                    or y == h - 1
                    or snap[y - 1, x] == 0
                    or snap[y + 1, x] == 0
                    or snap[y, x - 1] == 0
                    or snap[y, x + 1] == 0
                ):
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shadow-Monarch midnight steel & violet-indigo soul flame helpers
# ---------------------------------------------------------------------------
def fill_midnight_steel(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    light_bias: int = 0,
    seed: int = 1,
) -> None:
    """Fill a Gothic midnight-steel/slate surface lit from top-left."""
    kur = R["kuro"]
    til = R["tile"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fx = (x - x0) / max(1, x1 - x0)
            fy = (y - y0) / max(1, y1 - y0)
            idx = int(round(4.4 - (0.75 * fx + 0.85 * fy) * 2.7)) + light_bias
            if ((x * 5 + y * 7 + seed) % 13) == 0:
                idx += 1
            idx = max(1, min(6, idx))
            col = til[min(5, idx)] if (x + y + seed) % 7 == 0 else kur[idx]
            c.px(x, y, col)


def draw_shadow_flame(c: Canvas, cx: int, y_base: int, half_w: int, height: int) -> None:
    """Ethereal violet-indigo-blue Shadow Monarch necrotic flame plume."""
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]
    wht = R["white"]

    for dy in range(height):
        y = y_base - dy
        t = dy / max(1, height - 1)
        wave = -1 if (dy % 4 in (1, 2)) else (1 if dy % 5 == 3 else 0)
        cur_hw = max(0, int(round(half_w * (1.0 - 0.80 * (t**1.15)))))
        if cur_hw == 0 and dy < height - 1:
            cur_hw = 1
        lx = cx - cur_hw + (wave if dy > 2 else 0)
        rx = cx + cur_hw + (wave // 2 if dy > 3 else 0)
        for x in range(lx, rx + 1):
            dist = abs(x - (lx + rx) / 2.0) / max(1.0, (rx - lx) / 2.0 + 0.5)
            if dist > 0.76 or dy >= height - 2:
                col = nav[1] if dy % 2 == 0 else pnk[0]
            elif dist > 0.50 or t > 0.72:
                col = pnk[2] if (x + y) % 2 == 0 else nav[3]
            elif dist > 0.25 or t > 0.42:
                col = nav[4] if (x + dy) % 2 == 0 else pnk[3]
            elif t > 0.18:
                col = nav[5] if (x + y) % 2 == 0 else blu[5]
            else:
                col = wht[6] if dist < 0.18 else pnk[4]
            c.px(x, y, col)

    # Floating violet-indigo shadow motes
    c.px(cx - max(2, half_w // 2), y_base - height - 1, nav[5])
    c.px(cx + max(1, half_w // 2), y_base - height, pnk[3])
    c.px(cx, y_base - height - 2, pnk[2])


# ---------------------------------------------------------------------------
# 1. hg-w03-shd-brz — 32x48 (2x3, Class A)
# 보랏빛 그림자 화로 기둥
# ---------------------------------------------------------------------------
def make_shd_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    nav = R["navy"]
    pnk = R["pink"]
    wht = R["white"]

    c.shadow_under(6, 27, 44, 46, nav[0])

    # Gothic stepped black-iron plinth (x=5..26, y=37..45)
    c.chamfer_rect(5, 39, 26, 45, 2, kur[0])
    fill_midnight_steel(c, 6, 40, 25, 44, light_bias=0, seed=3)
    c.chamfer_rect(6, 37, 25, 40, 2, kur[0])
    fill_midnight_steel(c, 7, 38, 24, 39, light_bias=2, seed=5)
    c.hline(8, 19, 38, ibu[6])

    # Gothic fluted pedestal shaft with violet soul-gem ring (x=11..20, y=24..38)
    c.rect(11, 24, 20, 38, kur[0])
    fill_midnight_steel(c, 12, 25, 19, 37, light_bias=0, seed=7)
    c.vline(13, 25, 37, ibu[5])
    c.vline(16, 25, 37, nav[1])
    c.hline(10, 21, 30, kur[0])
    c.hline(11, 20, 31, pnk[3])
    c.px(15, 31, wht[6])
    c.hline(10, 21, 32, kur[0])

    # Spiked Gothic black-iron fire basket (x=4..27, y=15..25)
    c.polygon([(4, 17), (27, 17), (23, 25), (8, 25)], kur[0])
    fill_midnight_steel(c, 7, 18, 24, 24, light_bias=0, seed=9)
    # Pierced Gothic trefoil vents glowing violet inside basket
    for vx in (11, 15, 19):
        c.vline(vx, 20, 23, pnk[2])
        c.px(vx, 21, nav[5])
    # Silver-edged Gothic spikes rising around basket rim
    for sx in (4, 8, 13, 18, 23, 27):
        c.vline(sx, 14, 19, kur[0])
        c.vline(sx, 15, 18, ibu[6] if sx < 16 else kur[4])

    # 3/4 Open Fire Bowl Rim + Glowing Violet Soul-Coal Bed (x=5..26, y=13..19)
    c.ellipse(15.5, 16.0, 10.8, 3.0, kur[0])
    c.ellipse(15.5, 16.0, 9.6, 2.2, ibu[5])
    c.ellipse(15.5, 16.2, 8.2, 1.6, nav[3])
    c.ellipse(15.5, 16.3, 6.2, 1.1, pnk[3])

    # Roaring Violet-Blue Shadow Flame Plume (y=2..16)
    draw_shadow_flame(c, 15, 16, 7, 14)

    return c


# ---------------------------------------------------------------------------
# 2. hg-w03-shd-obl — 32x64 (2x4, Class A)
# 부유하는 암흑 마력 오벨리스크
# ---------------------------------------------------------------------------
def make_shd_obl() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur = R["kuro"]
    ibu = R["ibushi"]
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]
    wht = R["white"]

    c.shadow_under(5, 28, 59, 62, nav[0])

    # Ground Rune Dais with 3/4 Glowing Summoning Pad directly beneath hovering monolith (y=49..60)
    c.chamfer_rect(4, 53, 27, 60, 3, kur[0])
    fill_midnight_steel(c, 5, 54, 26, 59, light_bias=0, seed=4)
    c.chamfer_rect(6, 49, 25, 54, 2, kur[0])
    fill_midnight_steel(c, 7, 50, 24, 53, light_bias=2, seed=6)
    c.ellipse(15.5, 51.5, 6.5, 1.8, nav[3])
    c.ellipse(15.5, 51.5, 4.2, 1.0, pnk[3])
    c.hline(14, 17, 51, wht[5])

    # Hovering Arcane Aura Threads in the 4px levitation air gap (y=45..49)!
    for ax, ay in ((11, 47), (15, 46), (16, 48), (20, 47)):
        c.px(ax, ay, nav[5])
        c.px(ax, ay + 1, pnk[2])

    # --- Lower Hovering Half of Split Obsidian Obelisk (x=9..22, y=28..45) ---
    c.polygon([(9, 29), (16, 27), (22, 30), (21, 44), (16, 46), (10, 44)], kur[0])
    fill_midnight_steel(c, 10, 30, 14, 43, light_bias=2, seed=3)
    fill_midnight_steel(c, 15, 30, 21, 43, light_bias=-1, seed=8)
    # Visible 3/4 glowing purple inner fracture plane on top of lower half!
    c.polygon([(10, 29), (16, 28), (21, 30), (16, 32)], pnk[3])
    c.hline(13, 18, 29, pnk[4])

    # --- Exposed Brilliant Purple Singularity Core bridging the split gap (y=22..30) ---
    c.ellipse(15.5, 25.5, 4.8, 3.2, nav[3])
    c.ellipse(15.5, 25.5, 3.5, 2.2, pnk[3])
    c.ellipse(15.5, 25.5, 2.0, 1.3, wht[6])
    # Arcing violet lightning tendrils outside the gap
    c.line(7, 23, 10, 27, nav[5])
    c.line(24, 24, 21, 28, pnk[3])

    # --- Upper Hovering Half of Split Obsidian Obelisk + 3/4 Pyramid Apex (x=8..23, y=2..24) ---
    c.polygon([(15, 2), (16, 2), (23, 9), (22, 23), (15, 25), (9, 22), (8, 9)], kur[0])
    # 3/4 Pyramid apex facets
    c.polygon([(15, 3), (15, 10), (9, 9)], ibu[6])
    c.polygon([(16, 3), (22, 9), (16, 10)], kur[2])
    fill_midnight_steel(c, 9, 10, 14, 21, light_bias=2, seed=5)
    fill_midnight_steel(c, 15, 10, 21, 22, light_bias=-1, seed=9)
    c.vline(14, 10, 22, ibu[5])

    # Glowing purple runes & energy veins feeding into both halves
    for ry in (13, 16, 19, 34, 37, 40):
        c.hline(14, 17, ry, pnk[3] if ry % 2 == 0 else blu[5])
        c.px(15, ry, wht[5] if ry in (19, 34) else pnk[4])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w03-shd-thr — 48x64 (3x4, Class A)
# 그림자 군주의 암흑 옥좌
# ---------------------------------------------------------------------------
def make_shd_thr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    ibu = R["ibushi"]
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]
    wht = R["white"]

    c.shadow_under(3, 45, 59, 62, nav[0])

    # --- 2-Step Midnight-Obsidian Royal Dais (x=2..45, y=48..61) ---
    c.chamfer_rect(2, 54, 45, 61, 2, kur[0])
    fill_midnight_steel(c, 3, 55, 44, 60, light_bias=1, seed=2)
    c.hline(4, 43, 55, ibu[5])
    c.hline(3, 44, 58, kur[0])
    c.chamfer_rect(5, 48, 42, 55, 2, kur[0])
    fill_midnight_steel(c, 6, 49, 41, 53, light_bias=2, seed=4)
    c.hline(7, 40, 49, ibu[6])
    # Royal midnight-violet & silver carpet runner down center of dais (x=18..29, y=48..61)
    c.rect(18, 48, 29, 60, nav[1])
    c.rect(19, 48, 28, 60, pnk[1])
    c.vline(19, 48, 60, ibu[6])
    c.vline(28, 48, 60, ibu[5])
    c.hline(20, 27, 54, pnk[3])

    # --- Towering Jagged Midnight-Steel Cathedral Backrest (x=8..39, y=2..43) ---
    spire_pts = [
        (8, 15), (11, 6), (15, 14), (19, 5), (23, 1), (24, 1),
        (28, 5), (32, 14), (36, 6), (39, 15), (37, 42), (10, 42),
    ]
    c.polygon(spire_pts, kur[0])
    inner_spire = [
        (10, 15), (11, 8), (15, 16), (19, 7), (23, 3), (24, 3),
        (28, 7), (32, 16), (36, 8), (37, 15), (35, 41), (12, 41),
    ]
    c.polygon(inner_spire, kur[2])
    # Silvered Gothic blade edges on top-left lit spires
    c.line(10, 15, 11, 8, ibu[7])
    c.line(16, 15, 19, 7, ibu[7])
    c.line(20, 7, 23, 3, ibu[7])
    c.vline(11, 16, 35, ibu[5])

    # Recessed Shadow-Monarch Winged Crest & Violet Velvet Back Panel (x=15..32, y=16..37)
    c.outline_rect(15, 16, 32, 37, ibu[5])
    c.rect(16, 17, 31, 36, nav[1])
    for ty in range(19, 36, 4):
        for tx in range(18, 31, 4):
            c.px(tx, ty, pnk[3])
            c.px(tx + 1, ty + 1, nav[0])
    # Glowing Sovereign Soul Gem set in high arch crest (x=21..26, y=8..14)
    c.polygon([(23, 7), (24, 7), (27, 11), (24, 15), (23, 15), (20, 11)], nav[4])
    c.rect(22, 10, 25, 12, pnk[4])
    c.vline(23, 10, 12, wht[6])

    # --- 3/4 Seat Cushion Plane & Front Skirt (x=13..34, y=36..49) ---
    c.outline_rect(13, 36, 34, 42, kur[0])
    c.rect(14, 37, 33, 41, nav[2])
    c.hline(14, 33, 37, nav[4])
    c.hline(14, 33, 41, pnk[1])
    c.outline_rect(13, 42, 34, 49, kur[0])
    fill_midnight_steel(c, 14, 43, 33, 48, light_bias=0, seed=7)
    c.hline(16, 31, 45, pnk[3])

    # --- Gauntleted Midnight-Steel Armrests with 3/4 Top Faces (Left x=7..14, Right x=33..40) ---
    for ax0, ax1, is_left in ((7, 14, True), (33, 40, False)):
        c.outline_rect(ax0, 31, ax1, 37, kur[0])
        fill_midnight_steel(c, ax0 + 1, 32, ax1 - 1, 36, light_bias=2 if is_left else 1)
        c.hline(ax0 + 1, ax1 - 1, 32, ibu[6] if is_left else ibu[5])
        c.rect(ax0 + 3, 34, ax0 + 4, 35, blu[5])
        c.outline_rect(ax0, 37, ax1, 50, kur[0])
        fill_midnight_steel(c, ax0 + 1, 38, ax1 - 1, 49, light_bias=0 if is_left else -1)
        c.vline(ax0 + 2, 39, 48, ibu[5])

    # Ethereal violet-blue arcane mist wisps curling off throne shoulders & steps
    for wx, wy, wcol in ((5, 22, nav[4]), (6, 21, pnk[3]), (42, 23, nav[4]), (41, 22, blu[5]), (9, 53, pnk[3]), (38, 53, nav[5])):
        c.px(wx, wy, wcol)
        c.px(wx, wy + 1, nav[2])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w03-shd-lnt — 32x64 (2x4, Class A)
# 영혼 등불 흑철 가로등
# ---------------------------------------------------------------------------
def make_shd_lnt() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]
    wht = R["white"]

    c.shadow_under(5, 22, 59, 62, nav[0])

    # Ornate Gothic Wrought-Iron Base Plinth on Left-Center (x=5..17, y=50..60)
    c.chamfer_rect(5, 55, 17, 60, 2, kur[0])
    fill_midnight_steel(c, 6, 56, 16, 59, light_bias=1)
    c.chamfer_rect(7, 50, 15, 55, 1, kur[0])
    fill_midnight_steel(c, 8, 51, 14, 54, light_bias=2)
    c.hline(8, 13, 51, ibu[6])

    # Twisted Wrought-Iron Vertical Lamp Shaft (x=9..13, y=7..50)
    for y in range(7, 51):
        c.px(9, y, kur[0])
        c.px(10, y, ibu[6] if y % 4 != 0 else stl[4])
        c.px(11, y, stl[4] if y % 4 != 2 else ibu[5])
        c.px(12, y, kur[2])
        c.px(13, y, kur[0])
    # Decorative Gothic collar nodes
    for ny in (20, 36):
        c.outline_rect(8, ny, 14, ny + 2, kur[0])
        c.hline(9, 13, ny + 1, ibu[6])
    # Top Gothic spike finial above post (x=10..12, y=2..7)
    c.vline(11, 2, 7, ibu[7])
    c.px(10, 5, kur[0])
    c.px(12, 5, kur[0])

    # Scrolled Swan-Neck Iron Bracket Arm arching right (x=13..24, y=4..14)
    c.line(13, 8, 19, 5, ibu[6])
    c.line(13, 9, 19, 6, kur[1])
    c.line(19, 5, 23, 8, ibu[5])
    c.line(19, 6, 23, 9, kur[0])
    # Scroll brace under arm
    c.line(13, 14, 18, 9, stl[4])
    c.px(16, 11, ibu[6])
    # Suspension chain at x=22..23, y=9..15
    c.vline(22, 9, 15, ibu[5])
    c.vline(23, 9, 15, kur[0])

    # --- Hanging Hexagonal Black-Iron Soul Lantern (x=17..27, y=15..31) ---
    # 3/4 Pyramid Lantern Hood Cap (y=15..20)
    c.polygon([(22, 14), (28, 19), (16, 19)], kur[0])
    c.polygon([(22, 15), (22, 18), (17, 18)], ibu[6])
    c.polygon([(23, 15), (27, 18), (23, 18)], kur[3])
    # Glowing Violet-Blue Glass Cage Body (x=18..26, y=20..28)
    c.outline_rect(18, 20, 26, 28, kur[0])
    c.rect(19, 21, 25, 27, nav[3])
    c.rect(20, 22, 24, 26, pnk[3])
    c.rect(21, 23, 23, 25, blu[5])
    c.px(22, 24, wht[6])
    # Iron mullion bar dividing lantern panes
    c.vline(22, 20, 21, kur[0])
    c.vline(22, 27, 28, kur[0])
    # Bottom spike finial under lantern (y=29..32)
    c.polygon([(19, 29), (25, 29), (22, 32)], kur[0])
    c.px(22, 30, ibu[5])

    # Floating soul sparks drifting from lantern
    c.px(15, 24, pnk[3])
    c.px(29, 22, nav[5])
    c.px(24, 34, pnk[2])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w03-shd-pil — 32x64 (2x4, Class A)
# 사슬 감긴 암흑 룬 기둥
# ---------------------------------------------------------------------------
def make_shd_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]
    wht = R["white"]

    c.shadow_under(5, 28, 59, 62, nav[0])

    # Molded Dark-Slate Crypt Plinth (x=4..27, y=50..60)
    c.chamfer_rect(4, 54, 27, 60, 2, kur[0])
    fill_midnight_steel(c, 5, 55, 26, 59, light_bias=0, seed=3)
    c.chamfer_rect(6, 50, 25, 55, 2, kur[0])
    fill_midnight_steel(c, 7, 51, 24, 54, light_bias=2, seed=5)
    c.hline(8, 20, 51, ibu[6])

    # Dark Crypt Pillar Shaft (x=8..23, y=11..51)
    c.rect(8, 11, 23, 51, kur[0])
    fill_midnight_steel(c, 9, 12, 12, 50, light_bias=2, seed=4)
    fill_midnight_steel(c, 13, 12, 18, 50, light_bias=-1, seed=7)  # recessed rune channel
    fill_midnight_steel(c, 19, 12, 22, 50, light_bias=0, seed=9)
    c.vline(12, 12, 50, ibu[5])
    c.vline(19, 12, 50, kur[1])

    # Visible 3/4 Gothic Abacus Capital Top Plane (x=5..26, y=3..12)
    c.outline_rect(5, 3, 26, 9, kur[0])
    fill_midnight_steel(c, 6, 4, 25, 8, light_bias=2, seed=2)
    c.hline(6, 25, 4, ibu[7])
    # Molded necking under capital (y=9..12)
    c.outline_rect(6, 9, 25, 12, kur[0])
    c.hline(7, 24, 10, ibu[5])
    c.hline(7, 24, 11, kur[2])

    # Glowing Purple Necromantic Runes inside vertical shaft channel
    for ry in (15, 19, 24, 29, 34, 39, 44):
        c.rect(14, ry, 17, ry + 2, nav[3])
        c.hline(15, 16, ry + 1, pnk[4] if ry % 2 == 1 else blu[5])
        if ry in (19, 34):
            c.px(15, ry + 1, wht[6])

    # Heavy Silvered Iron Chains wrapping diagonally in 3 loops around the pillar!
    for y_start in (16, 27, 39):
        for x in range(7, 25):
            yy = y_start + ((x - 7) // 3)
            phase = x % 3
            c.px(x, yy - 1, kur[0])
            c.px(x, yy + 2, kur[0])
            c.px(x, yy, ibu[7] if phase == 0 else ibu[5])
            c.px(x, yy + 1, stl[3] if phase != 2 else kur[2])

    # Hanging iron manacle ring on left-front
    c.outline_rect(10, 44, 13, 47, ibu[6])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w03-shd-sar — 64x32 (4x2, Class B)
# 군주의 석관·무덤 제단
# ---------------------------------------------------------------------------
def make_shd_sar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    ibu = R["ibushi"]
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]
    wht = R["white"]

    c.shadow_under(3, 61, 27, 30, nav[0])

    # Stepped Midnight-Slate Crypt Dais (x=2..61, y=22..28)
    c.outline_rect(2, 22, 61, 28, kur[0])
    fill_midnight_steel(c, 3, 23, 60, 27, light_bias=0, seed=4)
    c.hline(3, 60, 23, ibu[6])

    # Ornate Front Sarcophagus Chest with Silver-Edged Gothic Arch Panels (x=5..58, y=15..24)
    c.outline_rect(5, 15, 58, 24, kur[0])
    fill_midnight_steel(c, 6, 16, 57, 23, light_bias=0, seed=8)
    for px0 in range(8, 53, 9):
        c.outline_rect(px0, 17, px0 + 6, 22, ibu[5])
        c.rect(px0 + 1, 18, px0 + 5, 21, nav[1])
        c.hline(px0 + 2, px0 + 4, 19, pnk[3])

    # Broad 3/4 Beveled Royal Crypt Lid Top Plane (x=4..59, y=5..16, 12px deep!)
    c.outline_rect(4, 5, 59, 16, kur[0])
    fill_midnight_steel(c, 5, 6, 58, 15, light_bias=2, seed=6)
    # Gleaming silver perimeter trim on 3/4 lid top
    c.outline_rect(5, 6, 58, 14, ibu[6])
    c.hline(5, 58, 6, ibu[7])

    # Glowing Violet Soul-Rune Channel framing inner lid field (x=8..55, y=8..12)
    c.outline_rect(8, 8, 55, 12, nav[4])
    for gx in range(10, 54, 6):
        c.px(gx, 8, pnk[4])
        c.px(gx + 2, 12, blu[5])

    # Silver Sovereign Greatsword & Crown Relief sculpted down center of lid top!
    c.hline(14, 50, 10, ibu[7])      # blade
    c.vline(21, 7, 13, ibu[7])       # winged crossguard
    c.vline(22, 8, 12, ibu[5])
    c.rect(12, 9, 14, 11, pnk[4])    # violet pommel gem
    c.px(13, 10, wht[6])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w03-shd-alt — 48x48 (3x3, Class A)
# 암흑 수정 소환 제단
# ---------------------------------------------------------------------------
def make_shd_alt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]
    wht = R["white"]

    c.shadow_under(5, 44, 42, 45, nav[0])

    # 2-Step Octagonal Black-Stone Summoning Pedestal (x=5..42, y=28..44)
    c.chamfer_rect(5, 36, 42, 44, 4, kur[0])
    fill_midnight_steel(c, 6, 37, 41, 43, light_bias=0, seed=4)
    c.hline(9, 38, 37, ibu[5])

    # Upper pedestal drum + 3/4 Glowing Summoning Basin Top Plane (x=9..38, y=25..37)
    c.chamfer_rect(9, 26, 38, 37, 3, kur[0])
    fill_midnight_steel(c, 10, 31, 37, 36, light_bias=0, seed=7)
    # 3/4 Top plane (y=25..31)
    c.ellipse(23.5, 28.0, 14.2, 3.8, kur[0])
    c.ellipse(23.5, 28.0, 12.8, 3.0, ibu[5])
    c.ellipse(23.5, 28.0, 9.8, 2.2, nav[3])
    c.ellipse(23.5, 28.0, 6.5, 1.4, pnk[3])
    c.hline(21, 26, 28, wht[5])

    # 4 Silvered Gothic Claw Prongs curving upward from pedestal corners (y=20..30)
    for cx_p, dir_in in ((11, 1), (36, -1), (16, 1), (31, -1)):
        c.line(cx_p, 29, cx_p + dir_in * 2, 21, ibu[6])
        c.line(cx_p + 1, 29, cx_p + dir_in * 2 + 1, 21, kur[0])

    # --- Levitating Faceted Violet Soul Crystal Prism hovering at (cx=23.5, y=3..23) ---
    # Outer dark outline diamond
    crystal_pts = [(23, 3), (24, 3), (30, 12), (24, 22), (23, 22), (17, 12)]
    c.polygon(crystal_pts, kur[0])
    # Top-left bright lavender-pink facet
    c.polygon([(23, 4), (23, 13), (18, 12)], pnk[4])
    # Top-right royal violet-blue facet
    c.polygon([(24, 4), (29, 12), (24, 13)], nav[5])
    # Bottom-left mid violet facet
    c.polygon([(18, 13), (23, 13), (23, 21)], pnk[3])
    # Bottom-right deep indigo facet
    c.polygon([(24, 13), (29, 13), (24, 21)], nav[3])
    # Brilliant white-hot vertical core ridge & specular glint
    c.vline(23, 6, 17, wht[6])
    c.vline(24, 8, 15, blu[5])
    c.px(21, 8, wht[6])

    # Orbiting violet-blue soul motes between crystal and basin
    for sx, sy, scol in ((14, 14, pnk[3]), (33, 11, nav[5]), (19, 25, wht[6]), (28, 24, blu[5]), (15, 18, blu[4])):
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 8. hg-w03-shd-bnn — 32x48 (2x3, Class A)
# 그림자 군단 흑자색 군기
# ---------------------------------------------------------------------------
def make_shd_bnn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]
    wht = R["white"]

    c.shadow_under(8, 25, 44, 46, nav[0])

    # Gothic dark-steel stand base (x=8..23, y=39..45)
    c.chamfer_rect(8, 39, 23, 45, 2, kur[0])
    fill_midnight_steel(c, 9, 40, 22, 44, light_bias=1)
    c.hline(10, 19, 40, ibu[6])

    # Silver-tipped dark-steel lance shaft (x=14..17, y=1..41)
    c.vline(14, 4, 41, kur[0])
    c.vline(15, 2, 41, ibu[7])
    c.vline(16, 2, 41, stl[3])
    c.vline(17, 4, 41, kur[0])
    c.polygon([(15, 1), (16, 1), (18, 6), (13, 6)], ibu[6])
    c.vline(15, 2, 5, wht[6])

    # Winged Gothic crossbar (x=4..27, y=8..10)
    c.outline_rect(5, 8, 26, 10, kur[0])
    c.hline(6, 25, 9, ibu[6])
    c.px(4, 8, ibu[7])
    c.px(27, 8, ibu[5])

    # Frayed Midnight-Navy & Violet Shadow Legion Standard (x=7..24, y=10..37)
    for y in range(10, 38):
        for x in range(7, 25):
            # Triple swallowtail frayed Gothic bottom hem
            if y >= 31:
                if 11 <= x <= 13 and y >= 32 + abs(x - 12):
                    continue
                if 18 <= x <= 20 and y >= 32 + abs(x - 19):
                    continue
                if (x < 9 or x > 22) and y >= 34:
                    continue
            fold = (x - 7) % 5
            if x in (8, 23):  # silver filigree side border
                col = ibu[6] if x == 8 else ibu[4]
            elif fold in (0, 1):
                col = nav[3] if y < 25 else nav[2]
            elif fold == 2:
                col = pnk[1] if y < 27 else nav[1]
            else:
                col = nav[1]
            if y >= 34:
                col = pnk[3] if (x + y) % 2 == 0 else nav[4]
            c.px(x, y, col)

    # Glowing Violet-White Shadow Monarch Knight-Helm & Dagger Crest (y=14..26)
    c.polygon([(15, 13), (16, 13), (20, 18), (18, 25), (13, 25), (11, 18)], nav[5])
    c.polygon([(15, 15), (16, 15), (18, 19), (16, 24), (15, 24), (13, 19)], pnk[3])
    # Glowing Sovereign eyes & central blade line
    c.px(13, 19, wht[6])
    c.px(14, 20, blu[5])
    c.px(18, 19, wht[6])
    c.px(17, 20, blu[5])
    c.vline(15, 14, 25, wht[5])

    c.outline_silhouette(kur[0])
    return c


# ---------------------------------------------------------------------------
# 9. hg-w03-shd-gat — 64x48 (4x3, Class A)
# 암흑 성채 주철 대문
# ---------------------------------------------------------------------------
def make_shd_gat() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]
    wht = R["white"]

    c.shadow_under(3, 61, 44, 46, nav[0])

    # --- Gothic Spiked Arch Lintel & 3/4 Wall Top Plane (x=13..50, y=5..15) ---
    c.outline_rect(13, 5, 50, 10, kur[0])
    fill_midnight_steel(c, 14, 6, 49, 9, light_bias=2, seed=4)
    c.hline(14, 49, 6, ibu[6])
    # Spiked Gothic iron crest spikes along top ridge
    for sx in range(17, 48, 4):
        sh = 4 if sx in (31, 33) else 2
        c.vline(sx, 5 - sh, 5, ibu[7] if sx <= 32 else ibu[5])
    c.outline_rect(13, 10, 50, 15, kur[0])
    fill_midnight_steel(c, 14, 11, 49, 14, light_bias=0, seed=6)

    # --- Wrought-Iron Fortress Double Gates (x=14..49, y=15..44) ---
    c.outline_rect(14, 15, 49, 44, kur[0])
    # Upper pierced Gothic iron grille section (y=16..26) showing dark violet sanctuary glow behind bars
    c.rect(15, 16, 48, 26, nav[1])
    for bx in range(17, 48, 3):
        c.vline(bx, 16, 26, ibu[5] if bx < 31 else stl[3])
        c.vline(bx + 1, 16, 26, kur[0])
    # Lower solid cast-iron armored door panels (y=27..43)
    fill_midnight_steel(c, 15, 27, 30, 43, light_bias=1, seed=9)
    fill_midnight_steel(c, 33, 27, 48, 43, light_bias=0, seed=11)
    c.hline(15, 48, 27, ibu[6])
    c.hline(15, 48, 38, ibu[5])

    # Glowing Violet Seam & Radiant Sovereign Rune Seal Medallion locking the center (cx=31.5, cy=29)!
    for y in range(16, 44):
        c.px(31, y, pnk[4] if y % 2 == 0 else wht[6])
        c.px(32, y, nav[5] if y % 2 == 0 else blu[5])
    c.ellipse(31.5, 29.0, 6.2, 6.2, nav[3])
    c.ellipse_ring(31.5, 29.0, 5.5, 5.5, 1.3, pnk[4])
    c.ellipse(31.5, 29.0, 2.5, 2.5, blu[5])
    c.rect(31, 28, 32, 30, wht[6])

    # --- Twin Flanking Gothic Midnight-Stone & Cast-Iron Spire Piers (Left x=2..14, Right x=49..61) ---
    for tx0, tx1, is_left in ((2, 14, True), (49, 61, False)):
        # 3/4 Stepped Gothic Pier Cap (y=3..10, 8px deep!)
        c.outline_rect(tx0, 3, tx1, 10, kur[0])
        fill_midnight_steel(c, tx0 + 1, 4, tx1 - 1, 9, light_bias=2 if is_left else 1, seed=3)
        c.hline(tx0 + 1, tx1 - 1, 4, ibu[7] if is_left else ibu[5])
        mx = (tx0 + tx1) // 2
        c.vline(mx, 1, 4, ibu[7])  # spire finial
        # Pier front elevation (y=10..45)
        c.outline_rect(tx0, 10, tx1, 45, kur[0])
        fill_midnight_steel(c, tx0 + 1, 11, tx1 - 1, 44, light_bias=1 if is_left else -1, seed=7)
        # Glowing violet soul-slit window in each pier
        c.outline_rect(mx - 2, 19, mx + 2, 33, ibu[5])
        c.rect(mx - 1, 20, mx + 1, 32, nav[4])
        c.vline(mx, 22, 30, pnk[4])
        c.vline(mx, 25, 27, wht[6])
        # Flared Gothic plinth (y=40..45)
        c.outline_rect(tx0, 40, tx1, 45, kur[0])
        fill_midnight_steel(c, tx0 + 1, 41, tx1 - 1, 44, light_bias=1)
        c.hline(tx0 + 1, tx1 - 1, 41, ibu[5])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w03-shd-cir — 64x48 (4x3, Class D, decal=True)
# 그림자 소환 마법진 바닥 (Walkable flat decal)
# ---------------------------------------------------------------------------
def make_shd_cir() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    nav = R["navy"]
    pnk = R["pink"]
    blu = R["blue"]
    wht = R["white"]

    cx, cy = 31.5, 24.0
    rx_out, ry_out = 28.0, 19.0

    # Flat dark necrotic shadow disc lying flush on dungeon floor (no standing wall!)
    c.ellipse(cx, cy, rx_out, ry_out, ink[0])
    c.ellipse(cx, cy, rx_out - 2.0, ry_out - 1.4, nav[0])

    # Concentric 3/4 foreshortened luminous violet-blue arcane rings
    c.ellipse_ring(cx, cy, 26.5, 17.8, 1.5, nav[4])
    c.ellipse_ring(cx, cy, 25.8, 17.3, 0.9, pnk[3])
    c.ellipse_ring(cx, cy, 20.5, 13.8, 1.3, nav[5])
    c.ellipse_ring(cx, cy, 10.0, 6.8, 1.3, pnk[3])

    # Rune ticks around outer glyph track (between r=21 and r=25)
    for i in range(24):
        ang = (2.0 * math.pi * i) / 24.0
        gx = int(round(cx + 23.2 * math.cos(ang)))
        gy = int(round(cy + 15.6 * math.sin(ang)))
        c.px(gx, gy, blu[5] if i % 2 == 0 else pnk[4])

    # Inscribed 6-Point Foreshortened Hexagram Star (2 interlocking triangles)
    tri1 = []
    tri2 = []
    for k in range(3):
        a1 = -math.pi / 2.0 + k * (2.0 * math.pi / 3.0)
        a2 = math.pi / 2.0 + k * (2.0 * math.pi / 3.0)
        tri1.append((int(round(cx + 20.0 * math.cos(a1))), int(round(cy + 13.5 * math.sin(a1)))))
        tri2.append((int(round(cx + 20.0 * math.cos(a2))), int(round(cy + 13.5 * math.sin(a2)))))

    for tri, col_line in ((tri1, pnk[3]), (tri2, blu[4])):
        for i in range(3):
            p0 = tri[i]
            p1 = tri[(i + 1) % 3]
            c.line(p0[0], p0[1], p1[0], p1[1], nav[3])
            c.line(p0[0], p0[1], p1[0], p1[1], col_line)

    # 6 Glowing Soul-Node Sigils at Hexagram Vertices
    for vx, vy in tri1 + tri2:
        c.rect(vx - 1, vy - 1, vx + 1, vy + 1, pnk[4])
        c.px(vx, vy, wht[6])

    # Radiant Sovereign Core Eye Sigil in exact center of summoning circle
    c.ellipse(cx, cy, 4.5, 3.0, nav[4])
    c.ellipse(cx, cy, 2.6, 1.7, pnk[4])
    c.hline(30, 33, 24, wht[6])
    c.vline(31, 22, 26, blu[5])
    c.vline(32, 22, 26, wht[6])

    return c


# ---------------------------------------------------------------------------
# Batch registry, strict verifier & 5x2 4x QA preview sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w03-shd-brz", 2, 3, "Class A", make_shd_brz),
    ("hg-w03-shd-obl", 2, 4, "Class A", make_shd_obl),
    ("hg-w03-shd-thr", 3, 4, "Class A", make_shd_thr),
    ("hg-w03-shd-lnt", 2, 4, "Class A", make_shd_lnt),
    ("hg-w03-shd-pil", 2, 4, "Class A", make_shd_pil),
    ("hg-w03-shd-sar", 4, 2, "Class B", make_shd_sar),
    ("hg-w03-shd-alt", 3, 3, "Class A", make_shd_alt),
    ("hg-w03-shd-bnn", 2, 3, "Class A", make_shd_bnn),
    ("hg-w03-shd-gat", 4, 3, "Class A", make_shd_gat),
    ("hg-w03-shd-cir", 4, 3, "Class D (Decal)", make_shd_cir),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha values {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 316, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG03 Dungeon Rift Dimensions - Batch hg03_b08 Shadow-Monarch Necromancer Domain (4x QA + 1x | hunter-gate.json)",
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
        stage_y = y0 + 12 + (264 - sp4.height) // 2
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
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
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
