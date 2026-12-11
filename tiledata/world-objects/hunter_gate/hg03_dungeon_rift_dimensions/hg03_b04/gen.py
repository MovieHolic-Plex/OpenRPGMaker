#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG03 batch hg03_b04.

World: hunter_gate
Wave: hg03_dungeon_rift_dimensions / Batch: hg03_b04
Title: 악마성·화염 마계 던전 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top plane + front elevation,
             top-left directional lighting; Class D decal lies flat and walkable on ground).
"""
from __future__ import annotations

import json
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
# Shared obsidian / basalt / flame helpers
# ---------------------------------------------------------------------------
def fill_obsidian_plane(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    light_bias: int = 0,
    seed: int = 1,
) -> None:
    """Top-left lit dark basalt/obsidian block plane."""
    kur = R["kuro"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fx = (x - x0) / max(1, x1 - x0)
            fy = (y - y0) / max(1, y1 - y0)
            idx = int(round(4.6 - (0.75 * fx + 0.85 * fy) * 2.8)) + light_bias
            if ((x * 5 + y * 3 + seed) % 13) == 0:
                idx += 1
            elif ((x * 3 + y * 7 + seed) % 17) == 0:
                idx -= 1
            idx = max(1, min(6, idx))
            c.px(x, y, kur[idx])


def draw_flame_cluster(c: Canvas, cx: int, y_base: int, half_w: int, height: int) -> None:
    """Crisp multi-tongue demon fire roaring upward from y_base."""
    mpl = R["maple"]
    org = R["orange"]
    aka = R["aka"]
    wht = R["white"]
    red = R["red"]

    for dy in range(height):
        y = y_base - dy
        t = dy / max(1, height - 1)
        # Flickering asymmetric flame width
        wave = 1 if (dy % 4 in (1, 2)) else (-1 if dy % 5 == 3 else 0)
        cur_hw = max(0, int(round(half_w * (1.0 - 0.82 * (t**1.15)))))
        if cur_hw == 0 and dy < height - 1:
            cur_hw = 1
        lx = cx - cur_hw + (wave if dy > 2 else 0)
        rx = cx + cur_hw + (wave // 2 if dy > 3 else 0)
        for x in range(lx, rx + 1):
            dist = abs(x - (lx + rx) / 2.0) / max(1.0, (rx - lx) / 2.0 + 0.5)
            if dist > 0.78 or dy >= height - 2:
                col = red[2] if dy % 2 == 0 else mpl[3]
            elif dist > 0.52 or t > 0.72:
                col = org[2] if (x + y) % 2 == 0 else mpl[4]
            elif dist > 0.28 or t > 0.44:
                col = org[4]
            elif t > 0.20:
                col = org[5] if (x + dy) % 2 == 0 else aka[7]
            else:
                col = wht[6] if dist < 0.16 else org[5]
            c.px(x, y, col)

    # Secondary side flame tongues & floating sparks
    if half_w >= 4:
        for sx, sh in ((cx - half_w + 1, height // 2), (cx + half_w - 1, (height * 3) // 5)):
            for k in range(sh):
                yy = y_base - k
                col = mpl[3] if k >= sh - 2 else (org[3] if k >= sh // 2 else org[4])
                c.px(sx, yy, col)
    c.px(cx - max(2, half_w // 2), y_base - height - 1, org[4])
    c.px(cx + max(1, half_w // 2), y_base - height + 1, org[5])


# ---------------------------------------------------------------------------
# 1. hg-w03-dem-brz — 32x48 (2x3, Class A)
# 흑요석 화염 지옥 화로
# ---------------------------------------------------------------------------
def make_dem_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]
    mpl = R["maple"]
    red = R["red"]

    # Ground contact shadow
    c.shadow_under(6, 27, 44, 46, kur[0])

    # Stepped spiked obsidian plinth (y=37..45)
    c.chamfer_rect(5, 39, 26, 45, 2, kur[0])
    fill_obsidian_plane(c, 6, 40, 25, 44, light_bias=0, seed=2)
    # 3/4 plinth top shelf (y=37..40)
    c.chamfer_rect(6, 37, 25, 40, 2, kur[0])
    fill_obsidian_plane(c, 7, 38, 24, 39, light_bias=2, seed=4)
    c.hline(8, 18, 38, kur[5])
    # Corner iron claw spikes on base
    for sx, dx in ((4, -1), (27, 1)):
        c.px(sx, 43, kur[0])
        c.px(sx, 42, stl[4] if dx < 0 else kur[3])
        c.px(sx + dx, 44, kur[0])

    # Fluted obsidian-iron pedestal shaft (x=11..20, y=25..38)
    c.rect(11, 25, 20, 38, kur[0])
    fill_obsidian_plane(c, 12, 26, 19, 37, light_bias=0, seed=5)
    c.vline(13, 26, 37, kur[4])
    c.vline(16, 26, 37, kur[1])
    c.vline(18, 26, 37, kur[2])
    # Glowing heated demon collar ring around shaft
    c.hline(10, 21, 30, kur[0])
    c.hline(11, 20, 31, org[4])
    c.px(13, 31, org[5])
    c.hline(10, 21, 32, kur[0])

    # Wide jagged spiked obsidian brazier bowl (x=3..28, y=15..26)
    c.polygon([(4, 18), (27, 18), (23, 26), (8, 26)], kur[0])
    fill_obsidian_plane(c, 7, 19, 24, 25, light_bias=0, seed=9)
    # Glowing ember vents pierced in front of bowl
    for vx in (11, 15, 19):
        c.vline(vx, 21, 23, mpl[3])
        c.px(vx, 22, org[4])
    # Jagged iron fangs protruding around bowl rim
    for fx in (3, 7, 12, 19, 24, 28):
        c.vline(fx, 15, 20, kur[0])
        c.vline(fx, 16, 19, stl[4] if fx < 16 else kur[3])

    # 3/4 Open Top Rim Ellipse + Molten Coal Bed (x=4..27, y=13..19)
    c.ellipse(15.5, 16.0, 11.5, 3.3, kur[0])
    c.ellipse(15.5, 16.0, 10.2, 2.5, kur[4])
    c.ellipse(15.5, 16.2, 8.8, 1.9, mpl[3])
    c.ellipse(15.5, 16.3, 7.2, 1.4, org[4])
    c.hline(11, 20, 16, org[5])
    # Front sunlit iron rim highlight
    c.hline(8, 17, 19, stl[5])
    c.hline(18, 23, 19, kur[3])

    # Roaring Hellfire Plume (y=2..16)
    draw_flame_cluster(c, 15, 16, 7, 14)
    # Extra dark crimson smoke wisps & bright sparks
    c.px(7, 10, red[3])
    c.px(23, 9, org[3])
    c.px(13, 2, org[5])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w03-dem-pil — 32x64 (2x4, Class A)
# 악마 룬 소환 기둥
# ---------------------------------------------------------------------------
def make_dem_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]
    mpl = R["maple"]
    aka = R["aka"]
    wht = R["white"]

    c.shadow_under(5, 28, 59, 62, kur[0])

    # Stepped octagonal basalt plinth (y=49..60)
    c.chamfer_rect(4, 52, 27, 60, 3, kur[0])
    fill_obsidian_plane(c, 5, 53, 26, 59, light_bias=0, seed=11)
    # Visible 3/4 plinth top terrace (y=49..54)
    c.chamfer_rect(6, 49, 25, 54, 2, kur[0])
    fill_obsidian_plane(c, 7, 50, 24, 53, light_bias=2, seed=3)
    c.hline(8, 18, 50, kur[6])
    # Glowing magma crack in plinth front
    c.px(14, 56, mpl[4])
    c.px(15, 57, org[4])
    c.px(15, 58, org[5])

    # Tall tapered basalt obelisk shaft (x=8..23, y=10..50)
    c.rect(8, 10, 23, 50, kur[0])
    # Left lit bevel plane (x=9..12), broad front rune face (x=13..19), right shaded bevel (x=20..22)
    fill_obsidian_plane(c, 9, 11, 12, 49, light_bias=2, seed=6)
    fill_obsidian_plane(c, 13, 11, 19, 49, light_bias=0, seed=8)
    fill_obsidian_plane(c, 20, 11, 22, 49, light_bias=-2, seed=10)
    c.vline(12, 11, 49, kur[5])
    c.vline(19, 11, 49, kur[1])

    # Visible 3/4 Pyramidal Obsidian Crown Cap (y=2..12)
    c.polygon([(15, 2), (16, 2), (24, 9), (23, 12), (8, 12), (7, 9)], kur[0])
    # Top-left bright facet of pyramid
    c.polygon([(15, 3), (15, 10), (8, 9)], kur[5])
    c.line(15, 3, 9, 9, kur[6])
    # Top-right shaded facet of pyramid
    c.polygon([(16, 3), (23, 9), (16, 10)], kur[2])
    # Front bevel lip under crown
    c.hline(9, 22, 11, kur[4])
    c.hline(9, 22, 12, kur[0])
    # Glowing crimson eye crystal embedded in crown
    c.rect(14, 6, 17, 9, mpl[3])
    c.rect(15, 7, 16, 8, org[5])

    # Forged black-iron spike collars at y=18..20 and y=38..40
    for cy in (18, 38):
        c.outline_rect(7, cy, 24, cy + 3, kur[0])
        c.hline(8, 23, cy + 1, stl[4])
        c.hline(8, 23, cy + 2, kur[2])
        # Lateral spikes jutting left and right
        for d in range(1, 5):
            c.px(7 - d, cy + 1, stl[5] if d < 3 else stl[6])
            c.px(7 - d, cy + 2, kur[0])
            c.px(24 + d, cy + 1, kur[3])
            c.px(24 + d, cy + 2, kur[0])

    # Pulsing Fiery Red-Orange Summoning Runes carved down front shaft
    rune_rows = [
        (14, [14, 15, 16, 17]),
        (15, [14, 17]),
        (16, [15, 16]),
        (23, [14, 16, 18]),
        (24, [14, 15, 16, 17, 18]),
        (25, [16]),
        (26, [14, 15, 17, 18]),
        (28, [15, 16, 17]),
        (30, [14, 18]),
        (31, [15, 16, 17]),
        (32, [16]),
        (33, [14, 15, 17, 18]),
        (35, [15, 16, 17]),
        (43, [14, 15, 16, 17]),
        (44, [15, 17]),
        (45, [14, 16, 18]),
        (46, [15, 16]),
    ]
    for ry, rxs in rune_rows:
        for rx in rxs:
            # Soft fiery halo around rune
            for nx, ny in ((rx - 1, ry), (rx + 1, ry), (rx, ry - 1), (rx, ry + 1)):
                if 13 <= nx <= 19:
                    c.px(nx, ny, mpl[2])
    for idx_r, (ry, rxs) in enumerate(rune_rows):
        for rx in rxs:
            col = aka[7] if (idx_r + rx) % 3 == 0 else org[4]
            c.px(rx, ry, col)
    c.px(16, 24, wht[6])
    c.px(16, 31, org[5])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w03-dem-lav — 48x32 (3x2, Class B)
# 용암 분출 균열 암석
# ---------------------------------------------------------------------------
def make_dem_lav() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    mpl = R["maple"]
    aka = R["aka"]
    wht = R["white"]

    c.shadow_under(5, 45, 27, 30, kur[0])

    # Volcanic rock mound silhouette (x=2..45, y=4..29)
    mound_pts = [
        (8, 8), (16, 4), (30, 4), (39, 7), (45, 15),
        (44, 25), (37, 29), (11, 29), (3, 25), (2, 16),
    ]
    c.polygon(mound_pts, kur[0])
    # Inner charred basalt rock body
    inner_pts = [
        (9, 9), (16, 5), (30, 5), (38, 8), (43, 15),
        (42, 24), (36, 28), (12, 28), (4, 24), (3, 16),
    ]
    c.polygon(inner_pts, kur[2])

    # Faceted rocky ridges & top-left lit cliff shoulders
    c.polygon([(4, 16), (9, 9), (16, 5), (18, 14), (10, 21)], asp[4])
    c.polygon([(30, 5), (38, 8), (43, 15), (36, 18), (29, 12)], kur[1])
    c.line(9, 9, 16, 5, kur[5])
    c.line(4, 16, 9, 9, kur[5])
    c.line(18, 17, 13, 27, kur[0])
    c.line(31, 17, 35, 27, kur[0])

    # 3/4 Open Volcanic Crater Vent on Top Plane (cx=23, cy=11, rx=11, ry=4.5)
    c.ellipse(23.0, 11.5, 12.0, 4.8, kur[0])
    # Shaded inner back crater wall
    c.ellipse(23.0, 11.8, 10.6, 3.9, mpl[1])
    # Roaring molten magma lake inside crater mouth
    c.ellipse(23.0, 12.4, 9.5, 3.1, mpl[4])
    c.ellipse(23.0, 12.6, 7.8, 2.3, org[4])
    c.ellipse(22.5, 12.6, 5.2, 1.5, org[5])
    c.hline(20, 25, 12, wht[6])
    # Lava bubbles popping inside crater
    c.rect(17, 11, 18, 12, aka[7])
    c.px(28, 12, org[5])
    c.px(24, 9, org[4])

    # Sunlit front basalt crater rim lip + lava overflow spill Breach
    c.hline(13, 20, 16, kur[5])
    c.hline(27, 33, 16, kur[3])

    # Molten Lava Spill & Glowing Fissures streaming down front rock face (x=21..26, y=15..28)
    spill = [
        (22, 15, 25),
        (21, 16, 25),
        (21, 17, 26),
        (22, 18, 26),
        (22, 19, 25),
        (21, 20, 25),
        (20, 21, 24),
        (20, 22, 24),
        (21, 23, 25),
        (21, 24, 26),
        (20, 25, 26),
        (19, 26, 27),
        (20, 27, 26),
    ]
    for lx, yy, rx in spill:
        c.hline(lx - 1, rx + 1, yy, mpl[2])
        c.hline(lx, rx, yy, org[3])
        if rx - lx >= 2:
            c.hline(lx + 1, rx - 1, yy, org[5])
    c.vline(23, 16, 21, wht[6])

    # Secondary glowing cracks branching left and right
    for gx, gy in ((14, 19), (13, 20), (12, 21), (11, 22), (11, 23), (32, 19), (33, 20), (35, 21), (36, 22)):
        c.px(gx, gy, org[4])
        c.px(gx + 1, gy, mpl[3])

    c.outline_silhouette(kur[0])
    return c


# ---------------------------------------------------------------------------
# 4. hg-w03-dem-chn — 32x48 (2x3, Class A)
# 사슬 걸린 흑철 기둥
# ---------------------------------------------------------------------------
def make_dem_chn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    org = R["orange"]
    mpl = R["maple"]
    aka = R["aka"]

    c.shadow_under(5, 28, 43, 46, kur[0])

    # Riveted black-iron octagonal base plate (x=5..26, y=37..45)
    c.chamfer_rect(5, 37, 26, 45, 3, kur[0])
    fill_obsidian_plane(c, 6, 38, 25, 44, light_bias=1, seed=4)
    c.hline(8, 20, 38, stl[5])
    for rx in (8, 15, 23):
        c.px(rx, 43, stl[5])

    # Heavy forged black-iron post shaft (x=9..22, y=8..40)
    c.rect(9, 8, 22, 40, kur[0])
    # Metallic cylindrical shading: dark edge -> bright left highlight -> mid steel -> dark shadow
    for y in range(9, 40):
        c.px(10, y, stl[3])
        c.px(11, y, stl[5])
        c.px(12, y, ibu[6])
        c.px(13, y, stl[4])
        c.px(14, y, stl[3])
        c.px(15, y, kur[3])
        c.px(16, y, kur[2])
        c.px(17, y, kur[2])
        c.px(18, y, kur[1])
        c.px(19, y, kur[1])
        c.px(20, y, kur[2])
        c.px(21, y, kur[0])

    # Visible 3/4 Spiked Iron Crown Top Plane (x=8..23, y=3..11)
    c.ellipse(15.5, 8.0, 7.5, 3.0, kur[0])
    c.ellipse(15.5, 8.0, 6.4, 2.1, stl[4])
    c.hline(11, 18, 7, ibu[6])
    # Central iron spike finial rising from top plane (x=14..17, y=2..8)
    c.polygon([(15, 2), (16, 2), (18, 8), (13, 8)], kur[0])
    c.vline(15, 3, 7, ibu[6])
    c.vline(16, 3, 7, stl[3])

    # Brutal horizontal spikes jutting from post sides
    for sy in (13, 27):
        for dx in range(1, 5):
            c.px(9 - dx, sy, stl[6] if dx >= 3 else stl[4])
            c.px(9 - dx, sy + 1, kur[0])
            c.px(22 + dx, sy, kur[3])
            c.px(22 + dx, sy + 1, kur[0])

    # Heavy Heated Chains wrapped diagonally in 3 loops around the post + coiled on base!
    for loop_idx, y_start in enumerate((15, 22, 30)):
        heated = loop_idx in (0, 1)
        for x in range(8, 24):
            yy = y_start + ((x - 8) // 3)
            link_phase = (x + loop_idx) % 3
            c.px(x, yy - 1, kur[0])
            c.px(x, yy + 2, kur[0])
            if heated:
                col_hi = aka[7] if link_phase == 0 else org[4]
                col_lo = org[3] if link_phase != 2 else mpl[3]
            else:
                col_hi = ibu[6] if link_phase == 0 else stl[4]
                col_lo = stl[2]
            c.px(x, yy, col_hi)
            c.px(x, yy + 1, col_lo)

    # Hanging iron shackle ring on front + trailing heated chain links pooling on base
    c.outline_rect(13, 34, 18, 38, kur[0])
    c.outline_rect(14, 35, 17, 37, org[4])
    for cx_link, cy_link, hot in ((6, 41, False), (8, 42, True), (10, 42, True), (22, 42, False), (24, 41, False)):
        c.rect(cx_link, cy_link, cx_link + 2, cy_link + 1, org[4] if hot else stl[4])
        c.px(cx_link + 1, cy_link + 2, kur[0])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w03-dem-cry — 48x48 (3x3, Class A)
# 진홍 혈정석 군락
# ---------------------------------------------------------------------------
def draw_crimson_crystal(
    c: Canvas,
    x_mid: int,
    y_tip: int,
    y_bot: int,
    half_w: int,
    tilt: int = 0,
) -> None:
    """Draw a 3/4 faceted glowing blood-crimson crystal prism."""
    kur = R["kuro"]
    red = R["red"]
    pnk = R["pink"]
    mpl = R["maple"]
    wht = R["white"]

    shoulder_y = y_tip + max(4, (y_bot - y_tip) // 4)
    tx = x_mid + tilt
    # Outer dark outline polygon
    pts = [
        (tx, y_tip),
        (tx + half_w, shoulder_y),
        (x_mid + half_w, y_bot),
        (x_mid - half_w, y_bot),
        (tx - half_w, shoulder_y),
    ]
    c.polygon(pts, kur[0])

    # Top crown left facet (brightest specular) & right crown facet
    c.polygon([(tx, y_tip + 1), (tx, shoulder_y + 2), (tx - half_w + 1, shoulder_y)], pnk[4])
    c.polygon([(tx, y_tip + 1), (tx + half_w - 1, shoulder_y), (tx, shoulder_y + 2)], red[3])

    # Main vertical crystal body: left lit facet, center glowing core ridge, right deep ruby facet
    for y in range(shoulder_y + 1, y_bot):
        prog = (y - shoulder_y) / max(1, y_bot - shoulder_y)
        cx_cur = int(round(tx * (1.0 - prog) + x_mid * prog))
        lx = cx_cur - half_w + 1
        rx = cx_cur + half_w - 1
        for x in range(lx, rx + 1):
            if x < cx_cur:
                col = red[4] if (y - y_tip) < (y_bot - y_tip) // 2 else red[3]
                if x == lx:
                    col = pnk[4]
            elif x == cx_cur:
                col = pnk[5] if prog < 0.55 else red[4]
            else:
                col = red[2] if x < rx else mpl[2]
                if prog > 0.7:
                    col = red[1]
            c.px(x, y, col)

    # Specular glint at crown tip & ridge
    c.px(tx, y_tip + 2, wht[6])
    c.px(tx - 1, y_tip + 3, pnk[5])
    c.vline(tx, y_tip + 3, shoulder_y + 1, pnk[5])


def make_dem_cry() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    asp = R["asphalt"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]

    c.shadow_under(5, 44, 42, 45, kur[0])

    # Craggy obsidian rock bed (x=4..43, y=33..44)
    c.polygon([(4, 39), (10, 34), (24, 32), (38, 34), (43, 39), (40, 44), (8, 44)], kur[0])
    c.polygon([(5, 39), (10, 35), (24, 33), (37, 35), (42, 39), (39, 43), (9, 43)], kur[2])
    c.polygon([(6, 39), (11, 35), (22, 34), (19, 41), (9, 42)], asp[4])

    # Back-left and back-right secondary crimson spires
    draw_crimson_crystal(c, 13, 12, 38, 5, tilt=-3)
    draw_crimson_crystal(c, 34, 14, 38, 5, tilt=4)

    # Towering central blood-crystal monolith (x_mid=24, y=3..40)
    draw_crimson_crystal(c, 24, 3, 40, 7, tilt=0)

    # Front-left and front-right angled crystal shards overlapping base
    draw_crimson_crystal(c, 9, 24, 41, 4, tilt=-3)
    draw_crimson_crystal(c, 38, 23, 41, 4, tilt=3)
    draw_crimson_crystal(c, 20, 25, 42, 4, tilt=-1)

    # Glowing crimson base reflections on obsidian rock
    for gx, gy in ((14, 41), (15, 41), (24, 41), (25, 41), (32, 41), (28, 42)):
        c.px(gx, gy, red[3])
    c.px(24, 40, pnk[4])
    c.px(16, 42, mpl[3])

    c.outline_silhouette(kur[0])
    return c


# ---------------------------------------------------------------------------
# 6. hg-w03-dem-thr — 48x64 (3x4, Class A)
# 흑요석 마왕의 옥좌
# ---------------------------------------------------------------------------
def make_dem_thr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    aka = R["aka"]

    c.shadow_under(4, 45, 59, 62, kur[0])

    # --- 2-Step Jagged Obsidian Dais (x=2..45, y=49..61) ---
    # Step 1 (lower wider step, y=54..61)
    c.chamfer_rect(2, 54, 45, 61, 2, kur[0])
    fill_obsidian_plane(c, 3, 55, 44, 60, light_bias=1, seed=2)
    c.hline(4, 43, 55, kur[5])  # visible top lip of step 1
    c.hline(3, 44, 58, kur[0])  # riser seam
    fill_obsidian_plane(c, 3, 59, 44, 60, light_bias=-1, seed=5)
    # Step 2 (upper step, x=5..42, y=48..55)
    c.chamfer_rect(5, 48, 42, 55, 2, kur[0])
    fill_obsidian_plane(c, 6, 49, 41, 52, light_bias=2, seed=7)
    c.hline(7, 40, 49, kur[6])
    #Crimson demon carpet runner cascading down center of steps (x=18..29, y=48..61)
    c.rect(18, 48, 29, 60, red[1])
    c.rect(19, 48, 28, 60, red[2])
    c.vline(19, 48, 60, org[4])
    c.vline(28, 48, 60, org[3])
    c.hline(19, 28, 54, red[3])
    c.hline(19, 28, 58, mpl[1])

    # --- Towering 5-Horn Jagged Obsidian Backrest (x=9..38, y=3..43) ---
    back_pts = [
        (9, 13), (12, 6), (16, 14), (19, 5), (23, 2), (24, 2),
        (28, 5), (31, 14), (35, 6), (38, 13), (37, 42), (10, 42),
    ]
    c.polygon(back_pts, kur[0])
    inner_back = [
        (11, 14), (12, 8), (16, 16), (19, 7), (23, 4), (24, 4),
        (28, 7), (31, 16), (35, 8), (36, 14), (35, 41), (12, 41),
    ]
    c.polygon(inner_back, kur[2])
    # Top-left lit obsidian facets along horns
    c.line(11, 14, 12, 8, kur[6])
    c.line(17, 15, 19, 7, kur[6])
    c.line(20, 7, 23, 4, kur[6])
    c.vline(11, 15, 36, kur[5])

    # Recessed crimson tufted upholstery & glowing molten emblem on backrest (x=15..32, y=17..37)
    c.outline_rect(15, 17, 32, 37, kur[0])
    c.rect(16, 18, 31, 36, mpl[1])
    for ty in range(20, 36, 4):
        for tx in range(18, 31, 4):
            c.px(tx, ty, red[3])
            c.px(tx + 1, ty + 1, mpl[0])
    # Glowing ember trim framing backrest panel
    c.outline_rect(15, 17, 32, 37, org[3])
    c.hline(16, 31, 17, org[5])
    # Demon Lord fiery eye crest above panel (x=21..26, y=10..15)
    c.polygon([(23, 9), (24, 9), (27, 12), (24, 15), (23, 15), (20, 12)], mpl[3])
    c.rect(22, 11, 25, 13, org[5])
    c.vline(23, 11, 13, aka[7])

    # --- 3/4 Seat Plane & Front Skirt (x=13..34, y=36..49) ---
    # Deep 3/4 seat cushion top plane (y=36..42, 7px deep!)
    c.outline_rect(13, 36, 34, 42, kur[0])
    c.rect(14, 37, 33, 41, red[2])
    c.hline(14, 33, 37, red[4])
    c.hline(14, 33, 41, mpl[1])
    # Seat front apron (y=42..49)
    c.outline_rect(13, 42, 34, 49, kur[0])
    fill_obsidian_plane(c, 14, 43, 33, 48, light_bias=0, seed=9)
    c.hline(15, 32, 45, org[4])

    # --- Heavy Spiked Obsidian Armrests (Left x=7..14, Right x=33..40, y=31..50) ---
    for ax0, ax1, is_left in ((7, 14, True), (33, 40, False)):
        # 3/4 visible top plane of armrest (y=31..37, 7px deep!)
        c.outline_rect(ax0, 31, ax1, 37, kur[0])
        fill_obsidian_plane(c, ax0 + 1, 32, ax1 - 1, 36, light_bias=2 if is_left else 1, seed=3)
        c.hline(ax0 + 1, ax1 - 1, 32, kur[6] if is_left else kur[5])
        # Glowing ember gem set into front of armrest top
        c.rect(ax0 + 3, 34, ax0 + 4, 35, org[5])
        # Front vertical clawed pillar of armrest (y=37..50)
        c.outline_rect(ax0, 37, ax1, 50, kur[0])
        fill_obsidian_plane(c, ax0 + 1, 38, ax1 - 1, 49, light_bias=0 if is_left else -1, seed=8)
        c.vline(ax0 + 2, 39, 47, stl[4])
        # Claw talons at bottom of armrest
        c.px(ax0 + 1, 50, stl[5])
        c.px(ax0 + 4, 50, stl[5])
        c.px(ax1 - 1, 50, stl[4])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w03-dem-bnn — 32x48 (2x3, Class A)
# 찢어진 악마성 붉은 군기
# ---------------------------------------------------------------------------
def make_dem_bnn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    aka = R["aka"]

    c.shadow_under(8, 25, 44, 46, kur[0])

    # Spiked obsidian-iron stand base (x=8..23, y=39..45)
    c.chamfer_rect(8, 39, 23, 45, 2, kur[0])
    fill_obsidian_plane(c, 9, 40, 22, 44, light_bias=1, seed=3)
    c.hline(10, 19, 40, stl[5])

    # Forged black-iron pike pole (x=15..16, y=2..41)
    c.vline(14, 4, 41, kur[0])
    c.vline(15, 3, 41, ibu[6])
    c.vline(16, 3, 41, stl[3])
    c.vline(17, 4, 41, kur[0])
    # Pike halberd finial spearhead (y=1..7)
    c.polygon([(15, 1), (16, 1), (18, 6), (13, 6)], kur[0])
    c.vline(15, 2, 5, ibu[7])
    c.vline(16, 2, 5, stl[4])

    # Spiked iron crossbar (x=4..27, y=8..10)
    c.outline_rect(5, 8, 26, 10, kur[0])
    c.hline(6, 25, 9, stl[5])
    c.px(4, 9, ibu[6])
    c.px(27, 9, stl[4])
    c.px(3, 9, kur[0])
    c.px(28, 9, kur[0])

    # Scorched Dark-Crimson Tattered War Cloth (x=7..24, y=10..37)
    for y in range(10, 38):
        for x in range(7, 25):
            # Tattered twin-fang bottom edge + ragged side tears
            if y >= 31:
                # Deep central V-tear + jagged side fangs
                dist_c = abs(x - 15.5)
                if dist_c < (y - 30) * 0.9:
                    continue
                if x < 9 + (y - 33) or x > 22 - (y - 33):
                    continue
            if (y in (21, 22) and x == 24) or (y == 26 and x == 7):
                continue

            # Draped cloth folds lit from top-left
            fold = (x - 7) % 5
            if fold in (0, 1):
                col = red[3] if y < 25 else red[2]
            elif fold == 2:
                col = red[2] if y < 27 else mpl[2]
            else:
                col = red[1] if y < 28 else mpl[1]
            # Charred bottom hem & glowing ember cinders
            if y >= 33 or (y >= 30 and abs(x - 15.5) <= (y - 29)):
                col = mpl[0] if (x + y) % 2 == 0 else org[4]
            c.px(x, y, col)

    # Golden-orange horned Demon Crest emblazoned on banner center (y=14..25)
    horns = [
        (11, 15), (10, 14), (12, 16), (13, 17),
        (20, 15), (21, 14), (19, 16), (18, 17),
    ]
    for hx, hy in horns:
        c.px(hx, hy, org[5])
    # Demon skull / diamond sigil core
    c.polygon([(15, 16), (16, 16), (19, 20), (16, 25), (15, 25), (12, 20)], org[4])
    c.rect(14, 18, 17, 22, org[5])
    c.px(14, 19, kur[0])
    c.px(17, 19, kur[0])
    c.vline(15, 20, 23, aka[7])

    c.outline_silhouette(kur[0])
    return c


# ---------------------------------------------------------------------------
# 8. hg-w03-dem-gat — 64x48 (4x3, Class A)
# 흑철 성채 거대 철문
# ---------------------------------------------------------------------------
def make_dem_gat() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    org = R["orange"]
    mpl = R["maple"]
    aka = R["aka"]
    wht = R["white"]

    c.shadow_under(3, 61, 44, 46, kur[0])

    # --- Heavy Spiked Lintel Beam & 3/4 Fortress Wall Top Plane (x=12..51, y=5..16) ---
    # 3/4 visible stone-and-iron top deck across gatehouse lintel (y=5..10)
    c.outline_rect(12, 5, 51, 10, kur[0])
    fill_obsidian_plane(c, 13, 6, 50, 9, light_bias=2, seed=4)
    c.hline(13, 50, 6, kur[6])
    # Front lintel architrave with iron fangs (y=10..16)
    c.outline_rect(12, 10, 51, 16, kur[0])
    fill_obsidian_plane(c, 13, 11, 50, 15, light_bias=0, seed=7)
    # Glowing demon keystone crest in center of lintel (x=28..35, y=8..16)
    c.polygon([(28, 9), (35, 9), (34, 16), (29, 16)], kur[0])
    c.rect(29, 10, 34, 15, mpl[2])
    c.rect(30, 11, 33, 13, org[5])
    c.hline(31, 32, 12, wht[6])

    # --- Double Black-Iron Fortress Doors (x=14..49, y=16..44) ---
    c.outline_rect(14, 16, 49, 44, kur[0])
    # Left valve (x=15..30) & Right valve (x=33..48)
    for vx0, vx1, bias in ((15, 30, 1), (33, 48, 0)):
        fill_obsidian_plane(c, vx0, 17, vx1, 43, light_bias=bias, seed=12)
        # Vertical iron plank seams
        for sx in range(vx0 + 4, vx1, 4):
            c.vline(sx, 17, 43, kur[0])
            c.vline(sx + 1, 17, 43, stl[3])
        # Heavy horizontal riveted iron strap bands
        for by in (20, 30, 39):
            c.outline_rect(vx0, by, vx1, by + 3, kur[0])
            c.hline(vx0 + 1, vx1 - 1, by + 1, stl[4])
            c.hline(vx0 + 1, vx1 - 1, by + 2, kur[2])
            for rx in range(vx0 + 2, vx1 - 1, 4):
                c.px(rx, by + 1, ibu[6])

    # Ornate demon-ring knockers on left and right doors
    for kx in (25, 38):
        c.outline_rect(kx - 2, 24, kx + 2, 28, kur[0])
        c.outline_rect(kx - 1, 25, kx + 1, 27, org[4])
        c.px(kx, 24, aka[7])

    # BLAZING HELLFIRE SEAM glowing between the closed doors (x=31..32, y=16..44) & threshold!
    for y in range(16, 44):
        c.px(30, y, mpl[3])
        c.px(33, y, mpl[3])
        c.px(31, y, org[5] if y % 3 != 0 else wht[6])
        c.px(32, y, org[4] if y % 2 == 0 else aka[7])
    # Threshold light spill at bottom center
    c.hline(24, 39, 44, mpl[3])
    c.hline(27, 36, 44, org[4])
    c.hline(29, 34, 45, org[5])

    # --- Twin Flanking Spiked Basalt & Black-Iron Gate Towers (Left x=2..14, Right x=49..61) ---
    for tx0, tx1, is_left in ((2, 14, True), (49, 61, False)):
        # 3/4 Visible Tower Top Cap (y=3..10, 8px deep!)
        c.outline_rect(tx0, 3, tx1, 10, kur[0])
        fill_obsidian_plane(c, tx0 + 1, 4, tx1 - 1, 9, light_bias=2 if is_left else 1, seed=5)
        c.hline(tx0 + 1, tx1 - 1, 4, ibu[6] if is_left else kur[5])
        # Twin iron roof spikes on tower top
        for spx in (tx0 + 3, tx1 - 3):
            c.vline(spx, 1, 5, kur[0])
            c.vline(spx, 2, 4, ibu[6])
        # Front elevation of tower pier (y=10..45)
        c.outline_rect(tx0, 10, tx1, 45, kur[0])
        fill_obsidian_plane(c, tx0 + 1, 11, tx1 - 1, 44, light_bias=1 if is_left else -1, seed=9)
        # Masonry course lines & glowing vertical arrow-slit brazier slot
        for my in (18, 27, 36):
            c.hline(tx0 + 1, tx1 - 1, my, kur[0])
            c.hline(tx0 + 1, tx1 - 1, my + 1, kur[4] if is_left else kur[3])
        mid_x = (tx0 + tx1) // 2
        c.outline_rect(mid_x - 1, 20, mid_x + 1, 32, kur[0])
        c.vline(mid_x, 21, 31, org[4])
        c.vline(mid_x, 24, 28, org[5])
        # Stepped flared pier base (y=40..45)
        c.outline_rect(tx0 - 1 if tx0 > 2 else tx0, 40, tx1 + 1 if tx1 < 61 else tx1, 45, kur[0])
        fill_obsidian_plane(c, tx0 + 1, 41, tx1 - 1, 44, light_bias=1, seed=2)

    return c


# ---------------------------------------------------------------------------
# 9. hg-w03-dem-rck — 48x32 (3x2, Class C)
# 현무암 화산 암석 더미
# ---------------------------------------------------------------------------
def draw_basalt_boulder(
    c: Canvas,
    x0: int,
    y_top: int,
    w: int,
    top_h: int,
    front_h: int,
    bias: int = 0,
) -> None:
    """Draw an angular 3/4 columnar-basalt boulder with crisp flat top & vertical cliff faces."""
    kur = R["kuro"]
    asp = R["asphalt"]

    x1 = x0 + w
    y_mid = y_top + top_h
    y_bot = y_mid + front_h
    cut = max(2, w // 5)

    # Front vertical fractured cliff elevation
    c.polygon(
        [
            (x0, y_mid - 1),
            (x1, y_mid - 1),
            (x1 - 1, y_bot - 1),
            (x1 - cut, y_bot),
            (x0 + cut, y_bot),
            (x0 + 1, y_bot - 1),
        ],
        kur[0],
    )
    fill_obsidian_plane(c, x0 + 1, y_mid, x1 - 1, y_bot - 1, light_bias=-1 + bias, seed=x0)
    # Columnar vertical fracture seams
    c.vline(x0 + w // 3, y_mid, y_bot - 1, kur[0])
    c.vline(x0 + w // 3 + 1, y_mid, y_bot - 2, kur[4])
    c.vline(x0 + (2 * w) // 3, y_mid, y_bot - 1, kur[1])

    # 3/4 Visible fractured flat basalt top plane
    top_pts = [
        (x0 + cut, y_top),
        (x1 - cut, y_top),
        (x1, y_mid - 2),
        (x1 - cut + 1, y_mid),
        (x0 + cut - 1, y_mid),
        (x0, y_mid - 2),
    ]
    c.polygon(top_pts, kur[0])
    inner_top = [
        (x0 + cut, y_top + 1),
        (x1 - cut, y_top + 1),
        (x1 - 1, y_mid - 2),
        (x1 - cut + 1, y_mid - 1),
        (x0 + cut - 1, y_mid - 1),
        (x0 + 1, y_mid - 2),
    ]
    c.polygon(inner_top, asp[3 + max(0, bias)])
    c.hline(x0 + cut, x1 - cut - 1, y_top + 1, kur[6])
    c.hline(x0 + cut, x1 - cut, y_mid - 1, kur[4])


def make_dem_rck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    org = R["orange"]
    mpl = R["maple"]
    aka = R["aka"]

    c.shadow_under(4, 45, 27, 30, kur[0])

    # Back-left largest basalt block
    draw_basalt_boulder(c, 5, 5, 20, 7, 14, bias=1)
    # Back-right medium basalt block
    draw_basalt_boulder(c, 23, 7, 19, 6, 13, bias=0)
    # Front-left smaller angular rock
    draw_basalt_boulder(c, 3, 15, 15, 5, 8, bias=1)
    # Front-center/right overlapping basalt slab
    draw_basalt_boulder(c, 17, 13, 18, 6, 10, bias=0)
    # Rightmost small shard
    draw_basalt_boulder(c, 33, 17, 11, 4, 7, bias=-1)

    # Glowing orange embers & magma dust tucked into crevices between boulders
    ember_spots = [
        (17, 13), (18, 12), (24, 13), (25, 12),
        (15, 22), (16, 23), (17, 24),
        (33, 21), (34, 22), (22, 26), (26, 27), (10, 19),
    ]
    for idx, (ex, ey) in enumerate(ember_spots):
        c.px(ex - 1, ey, mpl[3])
        c.px(ex, ey, aka[7] if idx % 3 == 0 else org[4])
        c.px(ex, ey + 1, mpl[2])

    c.outline_silhouette(kur[0])
    return c


# ---------------------------------------------------------------------------
# 10. hg-w03-dem-mag — 48x32 (3x2, Class D, decal=True)
# 용암 균열 화산 바닥 (Walkable flat decal)
# ---------------------------------------------------------------------------
def make_dem_mag() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    mpl = R["maple"]
    aka = R["aka"]
    wht = R["white"]

    # Irregular flat volcanic obsidian patch (no standing vertical elevation, walkable decal)
    patch_pts = [
        (9, 4), (21, 3), (35, 4), (43, 8), (45, 15),
        (43, 23), (36, 27), (22, 28), (10, 27), (4, 22), (2, 14), (5, 8),
    ]
    c.polygon(patch_pts, kur[1])
    inner_pts = [
        (10, 5), (21, 4), (34, 5), (41, 9), (43, 15),
        (41, 22), (35, 26), (22, 27), (11, 26), (6, 21), (4, 14), (7, 9),
    ]
    c.polygon(inner_pts, asp[1])

    # Subtle flat obsidian crust texture
    for y in range(5, 27):
        for x in range(4, 44):
            if c.get_a(x, y) == 255:
                if (x * 7 + y * 5) % 11 == 0:
                    c.px(x, y, asp[2])
                elif (x * 3 + y * 9) % 13 == 0:
                    c.px(x, y, kur[2])

    # Branching Molten Magma Fissure Network across the flat obsidian floor
    branches = [
        [(7, 14), (14, 15), (22, 14), (30, 16), (39, 14)],
        [(22, 14), (19, 8), (14, 6)],
        [(22, 14), (25, 21), (21, 25)],
        [(30, 16), (34, 9), (38, 8)],
        [(30, 16), (33, 22), (38, 23)],
        [(14, 15), (11, 21), (8, 22)],
    ]
    # Draw heated dark-crimson halo around fissures first
    for br in branches:
        for i in range(len(br) - 1):
            x0, y0 = br[i]
            x1, y1 = br[i + 1]
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1)):
                c.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, mpl[2])
            # Top-left heated basalt plate bevel highlight
            c.line(x0, y0 - 2, x1, y1 - 2, kur[4])

    # Draw bright molten orange lava veins inside fissures
    for br in branches:
        for i in range(len(br) - 1):
            x0, y0 = br[i]
            x1, y1 = br[i + 1]
            c.line(x0, y0, x1, y1, org[4])
            c.line(x0, y0 + 1, x1, y1 + 1, mpl[4])

    # White-hot magma nexus intersections
    for nx, ny in ((22, 14), (14, 15), (30, 16)):
        c.rect(nx - 1, ny - 1, nx + 1, ny + 1, org[5])
        c.px(nx, ny, wht[6])
        c.px(nx + 1, ny, aka[7])

    return c


# ---------------------------------------------------------------------------
# Batch registry, strict verifier & 5x2 4x QA preview sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w03-dem-brz", 2, 3, "Class A", make_dem_brz),
    ("hg-w03-dem-pil", 2, 4, "Class A", make_dem_pil),
    ("hg-w03-dem-lav", 3, 2, "Class B", make_dem_lav),
    ("hg-w03-dem-chn", 2, 3, "Class A", make_dem_chn),
    ("hg-w03-dem-cry", 3, 3, "Class A", make_dem_cry),
    ("hg-w03-dem-thr", 3, 4, "Class A", make_dem_thr),
    ("hg-w03-dem-bnn", 2, 3, "Class A", make_dem_bnn),
    ("hg-w03-dem-gat", 4, 3, "Class A", make_dem_gat),
    ("hg-w03-dem-rck", 3, 2, "Class C", make_dem_rck),
    ("hg-w03-dem-mag", 3, 2, "Class D (Decal)", make_dem_mag),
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
        "HG03 Dungeon Rift Dimensions - Batch hg03_b04 Demon Castle & Flame Obsidian (4x QA + 1x | hunter-gate.json)",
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
