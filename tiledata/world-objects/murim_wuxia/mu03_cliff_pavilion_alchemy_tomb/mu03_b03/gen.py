#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu03_b03.

World: murim_wuxia / Wave: mu03_cliff_pavilion_alchemy_tomb / Batch: mu03_b03
Title: 고대 무림 비경·검총·선인 석굴 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front face, top-left directional light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def ring(self, cx: float, cy: float, r_in: float, r_out: float, col: RGBA) -> None:
        x_min = max(0, int(cx - r_out - 1))
        x_max = min(self.w - 1, int(cx + r_out + 1))
        y_min = max(0, int(cy - r_out - 1))
        y_max = min(self.h - 1, int(cy + r_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                d = math.hypot(x - cx, y - cy)
                if r_in <= d <= r_out:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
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
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[i + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.px(x, y, col)

    def outline_opaque(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.px(x, y, col)
                            break

    def moss_tuft(self, cx: int, cy: int, size: int = 2) -> None:
        mos = R["moss"]
        mid = R["midori"]
        if size <= 1:
            self.px(cx, cy, mos[2])
            self.px(cx, cy - 1, mos[4])
            return
        self.ellipse(cx, cy, size, max(1.0, size * 0.65), mos[1])
        self.ellipse(cx - 0.4, cy - 0.4, max(1.0, size - 0.6), max(0.8, size * 0.5), mos[3])
        self.px(cx - 1, cy - 1, mos[4])
        self.px(cx, cy - 1, mid[5])
        if size >= 3:
            self.px(cx + 1, cy, mos[2])
            self.px(cx - 2, cy, mos[3])

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_jian_angled(
    c: Canvas,
    bx: int,
    by: int,
    tx: int,
    ty: int,
    bright: bool = True,
    guard_bronze: bool = True,
    tassel: bool = False,
) -> None:
    """Draw a weathered ancient jian sword embedded at (bx, by) with hilt/pommel at (tx, ty)."""
    kur = R["kuro"]
    stl = R["steel"]
    kaw = R["kawara"]
    cha = R["cha"]
    tel = R["teal"]
    red = R["red"]
    wod = R["wood"]

    vx = tx - bx
    vy = ty - by
    length = max(1.0, math.hypot(vx, vy))
    ux, uy = vx / length, vy / length
    px_n, py_n = -uy, ux  # perpendicular normal

    guard_t = 0.68
    gx = bx + vx * guard_t
    gy = by + vy * guard_t

    # Blade body (embedded base -> crossguard)
    steps = int(length * guard_t * 2) + 2
    for s in range(steps + 1):
        t = (s / max(1, steps)) * guard_t
        cx = bx + vx * t
        cy = by + vy * t
        # Outline flanks
        c.px(round(cx - px_n * 1.3), round(cy - py_n * 1.3), kur[0] if bright else kur[1])
        c.px(round(cx + px_n * 1.3), round(cy + py_n * 1.3), kur[0] if bright else kur[1])
        # Shaded side + lit top-left bevel
        c.px(round(cx + px_n * 0.5), round(cy + py_n * 0.5), stl[3] if bright else kaw[3])
        c.px(round(cx - px_n * 0.5), round(cy - py_n * 0.5), stl[5] if bright else kaw[4])
        c.px(round(cx), round(cy), stl[6] if (bright and s % 4 != 2) else (stl[4] if bright else kaw[3]))

    # Grip & pommel (guard -> pommel tip)
    g_steps = int(length * (1.0 - guard_t) * 2) + 2
    for s in range(g_steps + 1):
        t = guard_t + (s / max(1, g_steps)) * (1.0 - guard_t)
        cx = bx + vx * t
        cy = by + vy * t
        c.px(round(cx - px_n * 0.9), round(cy - py_n * 0.9), kur[0])
        c.px(round(cx + px_n * 0.9), round(cy + py_n * 0.9), kur[0])
        c.px(round(cx), round(cy), wod[3] if s % 2 == 0 else wod[2])

    # Crossguard wings
    g_col_hi = cha[6] if guard_bronze else tel[4]
    g_col_mid = cha[4] if guard_bronze else tel[3]
    for w in (-2, -1, 0, 1, 2):
        wx = round(gx + px_n * w)
        wy = round(gy + py_n * w)
        c.px(wx, wy + 1, kur[0])
        c.px(wx, wy, g_col_hi if w <= 0 else g_col_mid)
    # Jade or bronze central boss on guard
    c.px(round(gx), round(gy), tel[5] if guard_bronze else cha[6])

    # Pommel cap
    c.px(tx, ty, g_col_hi)
    c.px(tx, ty - 1, kur[0])
    c.px(tx - 1, ty, kur[0])
    c.px(tx + 1, ty, kur[0])

    # Optional wind-frayed crimson silk tassel hanging from pommel
    if tassel:
        c.px(tx + 1, ty + 1, red[2])
        c.px(tx + 2, ty + 2, red[3])
        c.px(tx + 2, ty + 3, red[4])
        c.px(tx + 1, ty + 4, red[2])


# ---------------------------------------------------------------------------
# 1. mu-w03-tmb-swd — 48x48px (3x3, Class B)
# 바위에 꽂힌 수십 자루 고검 검총(劍塚) — Mossy mountain mound bristling with
# dozens of ancient weathered jian swords.
# ---------------------------------------------------------------------------
def make_tmb_swd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    ibu = R["ibushi"]
    mos = R["moss"]
    mid = R["midori"]
    stl = R["steel"]
    cha = R["cha"]
    tel = R["teal"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(23.5, 42.5, 21.0, 4.5, kur[0])
    c.ellipse(23.5, 43.0, 19.5, 3.5, kur[1])

    # --- Background layer of distant silhouette swords (behind summit rocks) ---
    bg_swords = [
        (12, 23, 8, 9),
        (16, 21, 14, 6),
        (20, 20, 19, 5),
        (28, 20, 30, 6),
        (32, 22, 36, 8),
        (36, 25, 42, 12),
        (10, 27, 4, 15),
    ]
    for bx, by, tx, ty in bg_swords:
        draw_jian_angled(c, bx, by, tx, ty, bright=False, guard_bronze=False, tassel=False)

    # --- 3/4 Layered Crag & Boulder Mound (y=19..45, x=3..44) ---
    # Main mound silhouette polygon
    mound_pts = [
        (4, 41), (3, 35), (7, 28), (13, 23), (19, 19), (28, 19),
        (35, 23), (41, 29), (44, 36), (43, 42), (35, 45), (12, 45),
    ]
    c.polygon(mound_pts, kur[0])

    # Upper-central granite peak top plane (y=20..27) + front cliff facets (y=27..44)
    # 1) Upper summit table (3/4 top face lit from top-left)
    c.polygon([(14, 24), (19, 20), (28, 20), (34, 24), (29, 28), (18, 28)], stn[4])
    c.polygon([(15, 23), (19, 20), (26, 20), (27, 24), (18, 25)], stn[5])
    # Summit front rock face
    c.polygon([(14, 24), (18, 28), (29, 28), (34, 24), (35, 33), (13, 33)], stn[2])
    c.polygon([(14, 25), (18, 28), (23, 28), (22, 33), (14, 32)], stn[3])
    c.polygon([(28, 28), (34, 25), (35, 33), (27, 33)], kur[2])

    # 2) Left shoulder boulder (x=5..17, y=27..42)
    c.polygon([(6, 33), (8, 28), (14, 27), (17, 30), (14, 34), (8, 34)], stn[4])
    c.hline(9, 13, 28, stn[5])
    c.polygon([(5, 34), (14, 34), (17, 30), (17, 42), (8, 43), (4, 40)], flg[2])
    c.polygon([(5, 34), (10, 34), (10, 42), (5, 40)], flg[3])
    c.vline(16, 31, 42, kur[1])

    # 3) Right shoulder boulder (x=30..43, y=28..43)
    c.polygon([(31, 30), (36, 27), (41, 30), (42, 34), (33, 34)], stn[3])
    c.hline(34, 39, 28, stn[4])
    c.polygon([(31, 34), (42, 34), (43, 41), (36, 44), (30, 42)], kur[2])
    c.polygon([(31, 34), (36, 34), (35, 42), (30, 41)], flg[2])

    # 4) Foreground central stepped stone shelf (x=12..34, y=31..44)
    c.polygon([(13, 33), (20, 31), (28, 31), (33, 34), (29, 37), (16, 37)], stn[4])
    c.hline(17, 25, 32, stn[5])
    c.polygon([(12, 36), (16, 37), (29, 37), (33, 34), (34, 43), (24, 45), (13, 44)], stn[2])
    c.polygon([(13, 37), (21, 37), (21, 44), (13, 43)], stn[3])
    c.polygon([(26, 37), (33, 36), (33, 43), (25, 44)], kur[2])

    # Deep crag fissures and stone strata cracks
    c.line(17, 28, 15, 35, kur[0])
    c.line(28, 27, 30, 35, kur[0])
    c.line(22, 37, 23, 44, kur[1])
    c.line(9, 35, 11, 41, kur[1])
    c.line(37, 35, 39, 41, kur[0])

    # Lush ancient cavern moss cushions draped across 3/4 boulder tops
    for mx, my, ms in ((19, 21, 3), (27, 22, 2), (10, 29, 3), (36, 29, 2), (18, 33, 3), (29, 35, 2), (13, 42, 2), (34, 42, 2)):
        c.moss_tuft(mx, my, ms)

    # --- Midground & Foreground Jian Swords Bristling Out of Rock Crevices ---
    fg_swords = [
        # (embed_x, embed_y, hilt_x, hilt_y, bright, bronze, tassel)
        (11, 30, 5, 18, True, True, False),
        (15, 27, 11, 12, True, False, False),
        (19, 25, 17, 8, True, True, False),
        (29, 25, 33, 9, True, False, False),
        (33, 28, 39, 14, True, True, False),
        (37, 32, 44, 21, True, False, False),
        (16, 34, 11, 21, True, True, False),
        (30, 34, 36, 21, True, True, True),
    ]
    for bx, by, tx, ty, br, gbr, tas in fg_swords:
        draw_jian_angled(c, bx, by, tx, ty, bright=br, guard_bronze=gbr, tassel=tas)
        # Rock socket shadow around entry point
        c.hline(bx - 1, bx + 1, by + 1, kur[0])

    # --- Hero Grandmaster Jian planted dead-center at summit (x=23..25, y=2..26) ---
    # Vertical steel blade with luminous qi-tempered edge
    c.rect(22, 11, 26, 25, kur[0])
    for y in range(11, 26):
        c.px(23, y, stl[6] if y < 20 else stl[5])  # top-left bright bevel
        c.px(24, y, ibu[6] if y % 3 != 0 else tel[5])  # faint jade-qi shimmer along ridge
        c.px(25, y, stl[3])
    # Embedded socket crack & moss wrap at y=25..26
    c.hline(21, 27, 25, kur[0])
    c.px(22, 26, mos[3])
    c.px(26, 25, mos[4])

    # Hero Taotie Bronze & Jade Crossguard (x=19..29, y=9..11)
    c.rect(19, 9, 29, 11, kur[0])
    c.hline(20, 28, 10, cha[5])
    c.px(19, 9, cha[6])
    c.px(20, 9, cha[7])
    c.px(28, 9, cha[4])
    c.px(29, 9, cha[3])
    c.rect(23, 9, 25, 10, tel[4])
    c.px(24, 9, tel[5])  # glowing jade heart inset

    # Hero Grip & Ring Pommel (x=23..25, y=2..8)
    c.rect(23, 3, 25, 8, kur[0])
    for y in range(4, 9):
        c.px(24, y, cha[6] if y % 2 == 0 else red[2])
    # Open bronze ring pommel at y=2..4
    c.rect(22, 1, 26, 4, kur[0])
    c.px(23, 2, cha[7])
    c.px(24, 2, cha[6])
    c.px(25, 2, cha[5])
    c.px(23, 3, cha[6])
    c.px(25, 3, cha[4])
    # Flowing crimson grandmaster tassel (x=26..30, y=3..9)
    c.line(26, 3, 29, 6, red[3])
    c.px(27, 3, red[4])
    c.px(29, 7, red[4])
    c.px(28, 7, red[2])
    c.px(30, 8, red[3])

    # Foreground broken blade shards stuck near base (y=36..44)
    # Left broken stub
    c.polygon([(8, 39), (6, 33), (8, 32), (10, 38)], kur[0])
    c.line(7, 33, 9, 38, stl[5])
    c.line(8, 34, 9, 39, stl[3])
    # Right embedded broken half-blade
    c.polygon([(22, 42), (24, 35), (26, 36), (25, 42)], kur[0])
    c.line(24, 36, 23, 41, stl[5])
    c.line(25, 37, 24, 41, stl[3])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w03-tmb-wall — 64x48px (4x3, Class A)
# 절세 무공 검보 음각된 거대 석벽 비석 — Towering mossy granite cliff slab
# deeply carved with ancient glowing sword diagrams.
# ---------------------------------------------------------------------------
def make_tmb_wall() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stn = R["stone"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    cha = R["cha"]
    mos = R["moss"]

    # Ground contact shadow
    c.ellipse(31.5, 44.0, 29.5, 3.2, kur[0])
    c.hline(5, 58, 46, kur[1])

    # --- 3/4 Monolithic Carved Granite Base Plinth (x=3..60, y=35..45) ---
    c.rect(3, 35, 60, 45, kur[0])
    c.px(3, 35, None)
    c.px(60, 35, None)
    # Visible 3/4 top ledge of plinth (y=36..38)
    c.rect(4, 36, 59, 38, stn[4])
    c.hline(4, 52, 36, stn[5])
    c.hline(5, 35, 37, stn[5])
    c.hline(4, 59, 39, kur[1])  # crisp overhang lip

    # Front vertical face of plinth (y=40..44) with 3 carved relief panels
    c.rect(4, 40, 59, 44, stn[2])
    c.vline(4, 40, 44, stn[4])
    c.vline(59, 40, 44, kur[1])
    for px0, px1 in ((7, 21), (24, 39), (42, 56)):
        c.rect(px0, 41, px1, 43, kur[2])
        c.hline(px0 + 1, px1 - 1, 42, stn[3])
        c.px(px0 + 2, 42, cha[4])  # bronze lotus stud
        c.px(px1 - 2, 42, cha[4])

    # --- Massive Cliff Stele Body (x=6..57, y=2..37) ---
    # Irregular weathered cliff-crown top silhouette
    stele_pts = [
        (6, 37), (6, 8), (9, 4), (17, 2), (28, 3), (38, 2),
        (49, 3), (55, 6), (57, 10), (57, 37),
    ]
    c.polygon(stele_pts, kur[0])

    # 3/4 Top Thickness Plane of Cliff Slab (y=3..9)
    c.polygon([(7, 9), (10, 5), (17, 3), (28, 4), (38, 3), (49, 4), (54, 7), (56, 9)], stn[4])
    c.polygon([(8, 8), (11, 5), (18, 3), (27, 4), (36, 3), (35, 7), (10, 8)], stn[5])
    c.hline(12, 24, 4, stn[6])
    c.hline(7, 56, 9, stn[3])

    # Outer granite pillar frame around recessed basalt tablet (y=10..36)
    c.rect(7, 10, 56, 36, stn[2])
    # Left 3/4 lit stone bevel (x=7..10)
    c.rect(7, 10, 9, 36, stn[4])
    c.vline(7, 10, 35, stn[5])
    # Right shaded stone bevel (x=54..56)
    c.rect(54, 10, 56, 36, kur[2])
    c.vline(56, 10, 36, kur[1])

    # --- Deeply Recessed Dark Polished Basalt Inscription Tablet (x=10..53, y=10..35) ---
    c.rect(10, 10, 53, 35, kur[0])
    c.rect(11, 11, 52, 34, kaw[1])
    # Subtle stone sheen gradient from top-left
    c.rect(11, 11, 30, 22, kaw[2])
    # Inner bevel shadow (top & left recessed under granite frame)
    c.hline(11, 52, 11, kur[0])
    c.vline(11, 11, 34, kur[0])
    # Bottom & right catch-light of recess
    c.hline(11, 52, 35, stn[4])
    c.vline(53, 11, 35, stn[3])

    # Natural ancient diagonal fissure crack across upper-right basalt
    c.line(40, 11, 45, 18, kur[0])
    c.line(45, 18, 49, 22, kur[0])
    c.px(41, 12, kaw[3])
    c.px(46, 19, kaw[3])

    # --- Glowing Jade-Qi Engraved Sword Manual Diagrams (검보 음각) ---
    # Soft qi aura halo around carvings (kaw[3] / tel[1..2])
    # Left panel (x=14..25): Stance I — Rising Crane Thrust + sweeping crescent sword arc
    c.ring(19.5, 22.0, 5.2, 6.2, tel[2])
    # Sweeping sword-qi crescent arc (top & right of figure)
    for ang_deg in range(-120, 45, 10):
        rad = math.radians(ang_deg)
        ax = round(19.5 + 6.0 * math.cos(rad))
        ay = round(22.5 + 6.0 * math.sin(rad))
        c.px(ax, ay, gls[5])
    c.px(19, 16, wht[6])
    c.px(24, 18, tel[5])
    # Engraved swordsman figure 1
    c.px(18, 19, tel[5])  # head
    c.line(18, 20, 18, 24, tel[4])  # torso
    c.line(18, 24, 16, 28, tel[4])  # back leg
    c.line(18, 24, 21, 28, tel[4])  # front lunging leg
    c.line(18, 21, 21, 19, tel[5])  # sword arm
    c.line(21, 19, 25, 15, wht[6])  # glowing upward jian blade!

    # Center panel (x=28..37): Grand Meridian Sword Seal & Heaven-Piercing Jian Diagram
    # Vertical engraved grand jian silhouette in center
    c.vline(32, 13, 30, tel[5])
    c.px(32, 13, wht[6])
    c.px(32, 14, wht[6])
    c.hline(30, 34, 26, tel[5])  # engraved crossguard
    c.vline(32, 27, 30, cha[6])  # golden-qi hilt
    # Orbiting qi meridian nodes & diamond dharma ring around central sword
    c.line(32, 15, 28, 21, tel[3])
    c.line(28, 21, 32, 27, tel[3])
    c.line(32, 27, 36, 21, tel[3])
    c.line(36, 21, 32, 15, tel[3])
    for nx, ny in ((32, 15), (28, 21), (36, 21), (32, 23)):
        c.px(nx, ny, wht[6])

    # Right panel (x=40..50): Stance II — Whirling Dragon Slash + twin qi waves
    for ang_deg in range(30, 220, 12):
        rad = math.radians(ang_deg)
        ax = round(44.5 + 5.5 * math.cos(rad))
        ay = round(23.0 + 5.0 * math.sin(rad))
        c.px(ax, ay, tel[4] if ang_deg > 120 else gls[6])
    c.px(44, 19, tel[5])  # head
    c.line(44, 20, 45, 24, tel[4])  # dynamic leaning torso
    c.line(45, 24, 42, 28, tel[4])
    c.line(45, 24, 48, 28, tel[4])
    c.line(44, 21, 40, 23, wht[6])  # horizontal sweeping jian slash
    c.px(39, 23, gls[6])

    # Vertical columns of ancient seal-script characters (전서체 구결)
    for sx in (13, 26, 38, 50):
        for sy in range(14, 32, 3):
            c.px(sx, sy, tel[4] if (sx + sy) % 2 == 0 else cha[5])
            c.px(sx, sy + 1, tel[2])

    # Lush overhanging cliff moss pads along crown, shoulders, and plinth base
    for mx, my, ms in ((12, 6, 3), (16, 5, 2), (35, 4, 3), (50, 7, 3), (8, 13, 2), (55, 24, 2), (9, 38, 3), (52, 38, 3), (22, 44, 2)):
        c.moss_tuft(mx, my, ms)
    # Hanging moss tendrils draping onto top edge of basalt tablet
    c.vline(14, 9, 13, mos[2])
    c.px(14, 12, mos[4])
    c.vline(36, 8, 12, mos[3])
    c.px(36, 12, mos[5])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w03-tmb-sar — 48x32px (3x2, Class A)
# 고대 무림 고수 옥빛 석관·검 — Carved pale granite ancient master's
# sarcophagus resting on dragon-relief plinth.
# ---------------------------------------------------------------------------
def make_tmb_sar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    cwh = R["coolwhite"]
    wht = R["white"]
    tel = R["teal"]
    mid = R["midori"]
    cha = R["cha"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(23.5, 27.5, 22.0, 3.2, kur[0])
    c.hline(4, 43, 29, kur[1])

    # --- Dragon-Relief Stone Plinth (x=3..44, y=19..28) ---
    c.rect(3, 19, 44, 28, kur[0])
    c.px(3, 19, None)
    c.px(44, 19, None)
    # 3/4 Top Ledge of Plinth (y=20..22)
    c.rect(4, 20, 43, 22, stn[4])
    c.hline(5, 38, 20, stn[5])
    c.hline(4, 43, 23, kur[1])

    # Plinth Front Relief Apron (y=24..27): undulating carved cloud-dragon frieze
    c.rect(4, 24, 43, 27, stn[2])
    c.rect(7, 24, 40, 26, kur[2])
    # Sculpted dragon body waves along plinth front
    for x in range(8, 40):
        wy = 25 + (1 if (x // 3) % 2 == 1 else 0)
        c.px(x, wy, stn[4])
        c.px(x, wy - 1, stn[5] if x < 26 else stn[3])
    # Corner stone beast feet
    c.rect(4, 24, 6, 27, stn[4])
    c.rect(41, 24, 43, 27, stn[2])
    c.px(11, 25, cha[5])  # dragon eye glint

    # --- Pale Jade-Tinted Granite Sarcophagus Body (x=6..41, y=12..21) ---
    c.rect(6, 12, 41, 21, kur[0])
    # Front vertical casket wall (y=14..20) in celadon-jade granite
    c.rect(7, 14, 40, 20, mid[5])
    c.vline(7, 14, 20, cwh[4])  # lit left corner
    c.vline(8, 14, 20, mid[6])
    c.vline(40, 14, 20, mid[3])  # shaded right corner
    c.hline(7, 40, 14, mid[2])  # shadow cast by overhanging lid

    # Three recessed jade-stone relief panels + patinated bronze corner fittings
    for px0, px1 in ((10, 17), (20, 27), (30, 37)):
        c.rect(px0, 15, px1, 19, mid[3])
        c.rect(px0 + 1, 16, px1 - 1, 18, mid[4])
        # Carved longevity/sword cloud motif inside panel
        c.hline(px0 + 2, px1 - 2, 17, mid[6])
        c.px((px0 + px1) // 2, 16, tel[5])

    # Patinated bronze vertical straps & corner brackets
    for bx in (7, 18, 29, 40):
        c.vline(bx, 14, 20, cha[4])
        c.px(bx, 15, cha[6])
        c.px(bx, 19, tel[3])

    # --- Heavy Chamfered 3/4 Sarcophagus Lid (x=5..42, y=4..13) ---
    c.polygon([(5, 12), (7, 5), (40, 5), (42, 12), (42, 13), (5, 13)], kur[0])
    # Wide visible 3/4 top lid plane (y=6..11) — luminous pale celadon granite
    c.polygon([(7, 11), (8, 6), (39, 6), (40, 11)], cwh[4])
    c.hline(8, 36, 6, wht[6])  # top-left crisp specular highlight
    c.hline(8, 38, 7, cwh[5])
    c.rect(9, 7, 38, 10, mid[7])  # pale jade-celadon lid stone
    # Raised inner carved border rectangle on lid top
    c.frame(10, 7, 37, 10, mid[5])
    c.hline(10, 36, 7, cwh[5])
    # Front chamfered lid lip (y=12)
    c.hline(6, 41, 12, mid[4])
    c.hline(6, 24, 12, mid[6])
    # Bronze lid corner clasps
    for lx in (6, 41):
        c.rect(lx, 11, lx, 12, cha[5])

    # --- Master's Ceremonial Heirloom Jian Resting Across Lid Top (x=12..36, y=8..9) ---
    # Jade-inlaid bronze scabbard + hilt lying horizontally
    c.hline(12, 36, 9, kur[0])
    # Pommel & wrapped hilt on left (x=12..17)
    c.px(12, 8, cha[7])
    c.hline(13, 16, 8, red[2])
    c.px(14, 8, cha[5])
    # Ornate bronze guard (x=17..18, y=7..9)
    c.vline(17, 7, 9, cha[6])
    c.px(17, 8, tel[5])
    # Scabbard body (x=18..35, y=8)
    c.hline(18, 35, 8, tel[3])
    for sx in (21, 27, 33):
        c.px(sx, 8, cha[6])  # bronze scabbard fittings
    c.px(19, 8, tel[5])
    c.px(24, 8, tel[5])
    c.px(30, 8, tel[5])
    c.px(36, 8, cha[7])  # chape tip

    # Weathered crimson silk talisman seal ribbon draped over lid & front wall (x=23..25, y=7..18)
    c.rect(23, 7, 25, 12, red[3])
    c.px(23, 7, red[4])
    c.rect(23, 13, 25, 17, red[2])
    c.vline(24, 13, 17, cha[6])  # gold seal script thread
    c.px(23, 18, red[1])
    c.px(25, 18, red[1])

    # Cavern moss accents on plinth and right lid corner
    c.moss_tuft(7, 21, 2)
    c.moss_tuft(39, 6, 2)
    c.moss_tuft(40, 22, 2)

    return c


# ---------------------------------------------------------------------------
# 4. mu-w03-tmb-door — 64x64px (4x4, Class A)
# 태극 음양 회전 석문(기관 비밀문) — Massive recessed circular stone cave
# vault door carved with interlocking Taiji halves.
# ---------------------------------------------------------------------------
def make_tmb_door() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    kur = R["kuro"]
    stn = R["stone"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    cwh = R["coolwhite"]
    wht = R["white"]
    tel = R["teal"]
    cha = R["cha"]

    # Threshold ground contact shadow
    c.ellipse(31.5, 60.0, 29.5, 3.0, kur[0])
    c.hline(5, 58, 62, kur[1])

    # --- Massive 3/4 Cave Stone Archway Frame & Lintel (x=2..61, y=2..60) ---
    arch_pts = [
        (3, 59), (3, 12), (8, 5), (17, 2), (46, 2), (55, 5), (60, 12), (60, 59),
    ]
    c.polygon(arch_pts, kur[0])

    # 3/4 Stepped Top Lintel Plane of Cave Vault Portal (y=3..9)
    c.polygon([(5, 11), (9, 6), (17, 3), (46, 3), (54, 6), (58, 11)], stn[4])
    c.polygon([(7, 9), (10, 6), (18, 3), (43, 3), (41, 7), (12, 8)], stn[5])
    c.hline(18, 36, 3, stn[6])
    c.hline(5, 58, 11, kur[1])  # lintel overhang shadow

    # Front Stone Jamb Pillars & Arch Surround (y=12..54)
    c.rect(4, 12, 59, 54, stn[2])
    # Left pillar highlight bevel & masonry blocks
    c.rect(4, 12, 10, 53, stn[3])
    c.vline(4, 12, 53, stn[5])
    c.vline(5, 12, 53, stn[4])
    # Right pillar deep shadow bevel
    c.rect(53, 12, 59, 53, kur[2])
    c.vline(59, 12, 53, kur[1])
    # Horizontal ashlar stone joint lines across jamb pillars
    for jy in (19, 27, 35, 43, 50):
        c.hline(4, 13, jy, kur[1])
        c.hline(4, 12, jy + 1, stn[4])
        c.hline(50, 59, jy, kur[0])
        c.hline(51, 58, jy + 1, stn[2])

    # --- 3/4 Stepped Stone Threshold Sill at Bottom (x=2..61, y=53..60) ---
    c.rect(2, 53, 61, 60, kur[0])
    # Visible 3/4 top step of threshold (y=54..56) with wheel-track groove
    c.rect(3, 54, 60, 56, stn[4])
    c.hline(4, 48, 54, stn[5])
    c.hline(18, 45, 55, kur[1])  # recessed door track slot
    # Front vertical riser of threshold (y=57..59)
    c.rect(3, 57, 60, 59, stn[2])
    c.vline(31, 54, 59, kur[0])  # central mechanical split seam

    # --- Deeply Recessed Circular Vault Drum (cx=31.5, cy=32.5, r=22) ---
    cx, cy = 31.5, 32.5
    c.ellipse(cx, cy, 22.2, 22.2, kur[0])

    # Outer carved stone bezel & patinated bronze gear-tooth track ring (r=18.2..21.2)
    for y in range(10, 56):
        for x in range(9, 55):
            d = math.hypot(x - cx, y - cy)
            if 18.2 < d <= 21.2:
                ang = math.atan2(y - cy, x - cx)
                tooth = int(round((ang + math.pi) / (2 * math.pi) * 24)) % 2 == 0
                if d > 20.2:
                    # Recessed shadow at top-left, catch-light at bottom-right
                    c.px(x, y, kur[0] if (x + y < 63) else stn[4])
                elif tooth:
                    c.px(x, y, cha[5] if (x + y < 64) else cha[3])
                else:
                    c.px(x, y, tel[3] if (x + y < 64) else tel[1])

    # Four Heavy Bronze Mechanical Locking Bolts clamping outer ring (N, S, E, W)
    # West & East horizontal locking pistons
    for bx0, bx1 in ((7, 13), (50, 56)):
        c.rect(bx0, 30, bx1, 35, kur[0])
        c.rect(bx0 + 1, 31, bx1 - 1, 32, cha[6])
        c.rect(bx0 + 1, 33, bx1 - 1, 34, tel[3])
    # Top keystone bronze dragon-seal plaque (x=28..35, y=8..14)
    c.rect(28, 8, 35, 14, kur[0])
    c.rect(29, 9, 34, 13, cha[5])
    c.hline(29, 33, 9, cha[7])
    c.rect(30, 10, 33, 12, tel[4])
    c.px(31, 10, wht[6])

    # --- Interlocking Carved Stone Taiji (Yin-Yang) Vault Halves (r <= 17.8) ---
    R_disk = 17.5
    R_lobe = R_disk / 2.0  # 8.75
    top_cy = cy - R_lobe   # 23.75
    bot_cy = cy + R_lobe   # 41.25

    for y in range(14, 52):
        for x in range(13, 51):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d > R_disk:
                continue

            # Classic vertical S-curve Taiji partition + 1px mechanical split seam
            d_top = math.hypot(dx, y - top_cy)
            d_bot = math.hypot(dx, y - bot_cy)

            is_seam = False
            if d > R_disk - 1.0:
                is_seam = True
            elif d_top <= R_lobe:
                if abs(d_top - R_lobe) < 0.75 and dx > 0:
                    is_seam = True
                is_yang = True
            elif d_bot <= R_lobe:
                if abs(d_bot - R_lobe) < 0.75 and dx < 0:
                    is_seam = True
                is_yang = False
            else:
                if abs(dx) < 0.65:
                    is_seam = True
                is_yang = dx < 0

            if is_seam:
                c.px(x, y, kur[0])
                continue

            # Engraved concentric cloud-ring texture inside stone halves
            ring_tex = int(d) in (7, 13) and ((x + y) % 3 == 0)

            if is_yang:
                # Pale carved celadon-marble Yang half (lit from top-left)
                light = (-dx - dy) / (R_disk * 1.4)
                if light > 0.35:
                    col = wht[5] if not ring_tex else cwh[3]
                elif light > -0.15:
                    col = cwh[4] if not ring_tex else cwh[2]
                else:
                    col = cwh[3] if not ring_tex else cwh[1]
                # Crisp inner bevel highlight along top-left edge
                if R_disk - 2.0 < d <= R_disk - 1.0 and (dx + dy < 0):
                    col = wht[6]
                c.px(x, y, col)
            else:
                # Deep carved basalt/slate Yin half
                light = (-dx - dy) / (R_disk * 1.4)
                if light > 0.2:
                    col = kaw[3] if not ring_tex else kaw[4]
                elif light > -0.25:
                    col = kaw[2] if not ring_tex else kaw[3]
                else:
                    col = kaw[1] if not ring_tex else ibu[2]
                c.px(x, y, col)

    # Taiji Eyes (기관 핵심 안구):
    # 1) Upper Yang half eye (cx=31.5, cy=23.75): Dark basalt socket with bronze/teal core
    c.ellipse(31.5, 24.0, 3.2, 3.2, kur[0])
    c.ellipse(31.5, 24.0, 2.2, 2.2, kaw[1])
    c.px(31, 23, tel[3])
    c.px(32, 24, cha[5])

    # 2) Lower Yin half eye (cx=31.5, cy=41.25): Luminous pale-jade night-pearl socket
    c.ellipse(31.5, 41.0, 3.2, 3.2, kur[0])
    c.ellipse(31.5, 41.0, 2.2, 2.2, tel[4])
    c.px(31, 40, wht[6])
    c.px(32, 40, tel[5])
    c.px(31, 41, tel[5])

    # Subtle Bagua corner glyph carvings on upper/lower stone spandrels
    for gx, gy in ((9, 15), (54, 15), (9, 47), (54, 47)):
        c.hline(gx - 1, gx + 1, gy - 1, tel[3])
        c.hline(gx - 1, gx + 1, gy + 1, tel[3])

    # Cavern moss cushions on lintel shoulders & threshold corners
    for mx, my, ms in ((12, 6, 3), (48, 5, 3), (55, 10, 2), (7, 53, 3), (56, 53, 2)):
        c.moss_tuft(mx, my, ms)

    return c


# ---------------------------------------------------------------------------
# 5. mu-w03-tmb-stat — 48x64px (3x4, Class A)
# 검 쥔 고대 선인 풍화된 대형 석상 — Ancient mossy stone statue of a bearded
# sword immortal in flowing robes.
# ---------------------------------------------------------------------------
def make_tmb_stat() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    stn = R["stone"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    tel = R["teal"]
    cha = R["cha"]
    mos = R["moss"]

    # Ground contact shadow
    c.ellipse(23.5, 59.5, 18.0, 3.5, kur[0])
    c.hline(8, 39, 62, kur[1])

    # --- 3/4 Carved Lotus & Granite Pedestal (x=8..39, y=45..60) ---
    # Lower stepped plinth (x=8..39, y=54..60)
    c.rect(8, 54, 39, 60, kur[0])
    c.rect(9, 55, 38, 56, stn[4])  # 3/4 step ledge
    c.hline(9, 32, 55, stn[5])
    c.rect(9, 57, 38, 59, stn[2])  # front riser
    c.rect(14, 57, 33, 58, kur[2])

    # Upper lotus waist & top deck (x=10..37, y=45..54)
    c.rect(10, 45, 37, 54, kur[0])
    # Visible 3/4 pedestal top deck (y=46..48)
    c.rect(11, 46, 36, 48, stn[4])
    c.hline(12, 32, 46, stn[5])
    c.hline(11, 36, 49, kur[1])
    # Carved lotus petals along front face (y=50..53)
    c.rect(11, 50, 36, 53, stn[2])
    for lx in range(12, 36, 4):
        c.rect(lx, 50, lx + 2, 52, stn[4] if lx < 26 else stn[3])
        c.px(lx + 1, 50, stn[5] if lx < 24 else stn[3])
        c.vline(lx + 3, 50, 53, kur[1])

    # --- Towering Weathered Granite Sword Immortal Statue (x=11..36, y=2..47) ---
    # Lower Flowing Daoist Robe Skirt & Hem (x=12..35, y=30..47)
    robe_pts = [
        (16, 30), (31, 30), (35, 45), (33, 47), (14, 47), (12, 45),
    ]
    c.polygon(robe_pts, kur[0])
    for y in range(31, 47):
        half_w = 7 + (y - 30) * 4 // 16
        xl = 23 - half_w
        xr = 24 + half_w
        for x in range(xl + 1, xr):
            if x < 19:
                col = ibu[5] if x < 17 else ibu[4]
            elif x < 28:
                col = ibu[3]
            else:
                col = ibu[2] if x < 31 else kur[2]
            c.px(x, y, col)
    # Sculpted vertical drapery folds in stone robe
    c.line(18, 31, 16, 46, ibu[2])
    c.line(19, 31, 17, 46, ibu[5])
    c.line(29, 31, 31, 46, kur[1])
    c.line(27, 32, 28, 46, kur[2])
    # Stone shoe tips peeking under hem on pedestal top (y=46..47)
    c.rect(17, 46, 19, 47, stn[4])
    c.rect(28, 46, 30, 47, stn[3])

    # Upper Torso & Wide Flowing Immortal Sleeves (x=11..36, y=15..31)
    torso_pts = [
        (17, 15), (30, 15), (36, 21), (35, 29), (31, 31),
        (16, 31), (12, 29), (11, 21),
    ]
    c.polygon(torso_pts, kur[0])
    # 3/4 Top Shoulder Plane (strong top-left illumination!)
    c.polygon([(13, 20), (17, 16), (30, 16), (34, 20), (31, 22), (16, 22)], ibu[5])
    c.hline(16, 25, 16, ibu[6])
    c.hline(14, 22, 17, ibu[6])

    # Wide hanging left & right sleeves converging toward clasped hands
    # Left sleeve (lit side, x=12..21, y=19..29)
    c.polygon([(12, 21), (19, 19), (21, 24), (19, 30), (13, 28)], ibu[4])
    c.line(13, 21, 13, 27, ibu[6])
    c.line(15, 23, 18, 29, ibu[2])
    # Right sleeve (shaded side, x=26..35, y=19..29)
    c.polygon([(28, 19), (35, 21), (34, 28), (28, 30), (26, 24)], ibu[2])
    c.line(34, 22, 33, 28, kur[1])
    c.line(28, 23, 30, 29, kur[1])

    # Crossed Daoist Collar & Waist Sash (y=17..30)
    c.line(19, 17, 24, 22, ibu[6])
    c.line(28, 17, 24, 22, ibu[3])
    # Carved waist belt & weathered jade bi-pendant at y=29..31
    c.hline(17, 30, 29, stn[3])
    c.px(19, 30, tel[3])
    c.px(19, 31, tel[4])

    # --- Head, Topknot Crown & Flowing Immortal Beard (x=18..29, y=2..25) ---
    # Daoist topknot bun (3/4 top visible, y=2..7, x=21..26)
    c.rect(21, 2, 26, 6, kur[0])
    c.rect(22, 3, 25, 5, ibu[5])
    c.hline(22, 24, 3, ibu[6])  # top plane of bun
    # Weathered bronze-jade hairpin skewering topknot horizontally (x=19..28, y=4)
    c.hline(19, 28, 4, kur[0])
    c.px(19, 4, tel[5])
    c.px(20, 4, tel[4])
    c.px(27, 4, cha[5])
    c.px(28, 4, cha[6])

    # Cranium & serene bearded face (x=19..28, y=6..15)
    c.ellipse(23.5, 10.5, 4.8, 4.8, kur[0])
    c.ellipse(23.5, 10.5, 3.8, 3.8, ibu[4])
    # 3/4 Forehead/crown top plane
    c.hline(21, 25, 7, ibu[6])
    c.hline(20, 25, 8, ibu[5])
    # Sculpted stone brow & closed meditative eyes (y=10..11)
    c.hline(20, 22, 10, ibu[6])  # long immortal eyebrows
    c.hline(25, 27, 10, ibu[5])
    c.px(21, 11, kur[1])
    c.px(26, 11, kur[1])
    c.vline(23, 11, 12, ibu[5])  # nose bridge

    # Long Flowing Stone Beard cascading down chest (x=20..27, y=13..24)
    beard_pts = [(20, 13), (27, 13), (26, 21), (24, 24), (23, 24), (21, 21)]
    c.polygon(beard_pts, ibu[5])
    c.vline(21, 14, 20, cwh[4])  # bright beard highlight
    c.vline(22, 14, 22, ibu[6])
    c.vline(25, 14, 21, ibu[3])
    c.px(23, 24, ibu[6])

    # --- Clasped Stone Hands & Vertical Greatsword Planted on Pedestal (x=20..27, y=23..47) ---
    # Vertical carved stone jian blade descending between robe folds (x=22..25, y=28..47)
    c.rect(22, 28, 25, 47, kur[0])
    for y in range(29, 47):
        c.px(23, y, cwh[4] if y < 38 else ibu[5])  # lit left blade bevel
        c.px(24, y, ibu[3])  # shaded right blade bevel
    # Broad carved stone crossguard (x=19..28, y=27..29)
    c.rect(19, 27, 28, 29, kur[0])
    c.hline(20, 27, 28, ibu[5])
    c.px(20, 27, ibu[6])
    c.px(23, 28, tel[4])  # aged jade core in statue guard
    c.px(24, 28, tel[3])
    # Stone hands clasped calmly over sword pommel (x=21..26, y=23..27)
    c.rect(21, 23, 26, 26, kur[0])
    c.rect(22, 24, 25, 25, ibu[5])
    c.px(22, 24, ibu[6])

    # Ancient moss Blankets on statue shoulder, head side, sleeves & pedestal
    for mx, my, ms in ((16, 17, 3), (32, 19, 2), (14, 27, 2), (14, 46, 3), (34, 47, 2), (11, 55, 2)):
        c.moss_tuft(mx, my, ms)

    return c


# ---------------------------------------------------------------------------
# 6. mu-w03-tmb-mech — 32x32px (2x2, Class A)
# 청동 톱니·석판 기관 장치 발판대 — Ancient carved stone mechanism plinth
# with patinated bronze rotating gears and lever.
# ---------------------------------------------------------------------------
def make_tmb_mech() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stn = R["stone"]
    cha = R["cha"]
    tel = R["teal"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(15.5, 27.5, 13.5, 2.8, kur[0])
    c.hline(4, 27, 29, kur[1])

    # --- 3/4 Carved Granite Mechanism Plinth Box (x=3..28, y=9..28) ---
    c.rect(3, 9, 28, 28, kur[0])
    c.px(3, 9, None)
    c.px(28, 9, None)

    # 3/4 Top Stone Deck (x=4..27, y=10..19)
    c.rect(4, 10, 27, 19, stn[4])
    c.hline(5, 25, 10, stn[5])
    c.vline(4, 10, 19, stn[5])
    c.hline(4, 27, 20, kur[1])  # crisp front edge lip

    # Recessed dark gear chamber pit on top plane (x=6..25, y=11..18)
    c.rect(6, 11, 25, 18, kur[0])
    c.rect(7, 12, 24, 17, kur[1])

    # --- Interlocking Patinated Bronze Cogwheels in 3/4 Foreshortening ---
    # 1) Primary Large Bronze Gear (cx=12.0, cy=14.8, rx=4.8, ry=3.0)
    gx1, gy1 = 12.0, 14.8
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        tx = round(gx1 + 5.2 * math.cos(rad))
        ty = round(gy1 + 3.2 * math.sin(rad))
        c.px(tx, ty, cha[6] if deg in (135, 180, 225, 270) else cha[4])
    c.ellipse(gx1, gy1, 4.0, 2.4, tel[3])  # verdigris bronze rim
    c.ellipse(gx1, gy1, 3.0, 1.8, cha[5])
    c.hline(10, 13, 13, cha[7])  # specular bronze gleam
    c.rect(11, 14, 13, 15, kur[0])  # square axle hole
    c.px(12, 14, cha[6])

    # 2) Secondary Meshing Verdigris Gear (cx=19.5, cy=15.2, rx=3.3, ry=2.1)
    gx2, gy2 = 19.5, 15.2
    for deg in range(22, 382, 60):
        rad = math.radians(deg)
        tx = round(gx2 + 3.6 * math.cos(rad))
        ty = round(gy2 + 2.3 * math.sin(rad))
        c.px(tx, ty, tel[4] if ty <= 15 else tel[2])
    c.ellipse(gx2, gy2, 2.6, 1.6, cha[4])
    c.px(19, 14, tel[5])
    c.px(20, 15, kur[0])

    # --- Front Vertical Carved Stone Face (y=21..27, x=4..27) ---
    c.rect(4, 21, 27, 27, stn[2])
    c.vline(4, 21, 27, stn[4])
    c.vline(27, 21, 27, kur[1])
    # Front recessed bronze gear-window & glowing jade alignment indicator
    c.rect(7, 22, 20, 26, kur[0])
    c.rect(8, 23, 19, 25, kur[2])
    # Lower vertical bronze rack teeth visible through front slot
    for rx in range(9, 19, 2):
        c.vline(rx, 23, 25, cha[5] if rx < 15 else tel[3])
    # Glowing pale-jade lock indicator jewel on front-right (x=23..24, y=23..24)
    c.rect(22, 22, 25, 25, cha[3])
    c.px(23, 23, wht[6])
    c.px(24, 23, tel[5])
    c.px(23, 24, tel[4])
    c.px(24, 24, tel[3])

    # --- Protruding 3/4 Bronze Throw Lever & Jade Grip (x=22..27, y=3..16) ---
    # Slot collar on right side of top deck (x=22..25, y=13..17)
    c.rect(22, 13, 25, 17, kur[0])
    c.rect(23, 14, 24, 16, cha[3])
    # Angled bronze lever shaft rising up-right (from (23,15) to (25,6))
    c.line(22, 15, 24, 6, kur[0])
    c.line(24, 15, 26, 6, kur[0])
    c.line(23, 15, 25, 6, cha[6])
    # Ornate jade-and-bronze T-handle knob at top (x=22..27, y=3..6)
    c.rect(22, 3, 27, 6, kur[0])
    c.rect(23, 4, 26, 5, tel[4])
    c.px(23, 4, wht[6])
    c.px(24, 4, tel[5])
    c.px(26, 5, cha[6])

    # Cavern moss on left corner & base
    c.moss_tuft(6, 11, 2)
    c.moss_tuft(6, 26, 2)

    return c


# ---------------------------------------------------------------------------
# 7. mu-w03-tmb-lamp — 32x48px (2x3, Class A)
# 꺼지지 않는 야명주 얹힌 청동 석등 — Slender bronze cave pedestal cradling
# a luminous pale-jade night-pearl orb.
# ---------------------------------------------------------------------------
def make_tmb_lamp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stn = R["stone"]
    cha = R["cha"]
    tel = R["teal"]
    fol = R["foliage"]
    gls = R["glass"]
    wht = R["white"]
    mid = R["midori"]

    # Ground contact shadow
    c.ellipse(15.5, 43.5, 10.5, 3.0, kur[0])
    c.hline(7, 24, 45, kur[1])

    # --- 3/4 Stepped Granite & Bronze Pedestal Foot (x=7..24, y=35..44) ---
    # Lower octagonal/square stone base (x=7..24, y=39..44)
    c.rect(7, 39, 24, 44, kur[0])
    c.px(7, 39, None)
    c.px(24, 39, None)
    # 3/4 stone top face (y=40..41) catching subtle jade downlight
    c.rect(8, 40, 23, 41, stn[4])
    c.hline(9, 19, 40, tel[4])  # subtle pale-jade ambient reflection on stone!
    c.rect(8, 42, 23, 43, stn[2])
    c.px(8, 42, stn[4])

    # Cast verdigris-bronze lotus foot bell (x=9..22, y=34..39)
    c.polygon([(9, 39), (11, 34), (20, 34), (22, 39)], kur[0])
    c.hline(12, 19, 35, tel[4])
    c.rect(11, 36, 20, 38, tel[2])
    for lx in (11, 14, 17, 20):
        c.vline(lx, 36, 38, cha[5] if lx < 16 else cha[3])

    # --- Slender Patinated Bronze Pillar Shaft (x=12..19, y=18..34) ---
    c.rect(12, 18, 19, 34, kur[0])
    for y in range(19, 34):
        c.px(13, y, tel[4] if y < 25 else mid[5])  # top-left jade-lit bronze edge
        c.px(14, y, cha[5])
        c.px(15, y, tel[3])
        c.px(16, y, tel[2])
        c.px(17, y, cha[2])
        c.px(18, y, tel[1])

    # Mid-shaft ornate bronze bamboo-node & cloud fins (x=10..21, y=25..28)
    c.rect(10, 25, 21, 28, kur[0])
    c.hline(11, 20, 26, cha[6])
    c.hline(11, 20, 27, tel[3])
    c.px(11, 25, cha[7])
    c.px(20, 27, cha[3])

    # --- Ornate 3/4 Bronze Dragon-Claw / Lotus Cradle Basin (x=7..24, y=12..19) ---
    basin_pts = [(7, 13), (10, 18), (21, 18), (24, 13), (22, 11), (9, 11)]
    c.polygon(basin_pts, kur[0])
    # Basin rim illuminated from above by the night-pearl
    c.rect(10, 15, 21, 17, tel[2])
    c.hline(9, 22, 14, cha[5])
    c.hline(10, 21, 13, tel[5])  # inner cradle rim glowing with jade bounce light
    # Four upturned bronze dragon-claw prongs embracing the pearl
    for px0, hi in ((8, True), (12, True), (19, False), (23, False)):
        c.vline(px0, 10, 14, kur[0])
        c.vline(px0, 11, 13, cha[7] if hi else cha[5])
        c.px(px0, 10, cha[7] if hi else tel[4])

    # --- Luminous Pale-Jade Night-Pearl Orb (야명주, cx=15.5, cy=8.5, r=5.5) ---
    # Dark non-black deep-jade outline (tel[0]) so the glowing pearl pops crisply
    c.ellipse(15.5, 8.5, 5.6, 5.6, tel[0])
    c.ellipse(15.5, 8.5, 4.6, 4.6, tel[3])
    c.ellipse(15.2, 8.2, 3.8, 3.8, tel[4])
    c.ellipse(14.8, 7.8, 3.0, 3.0, tel[5])
    c.ellipse(14.3, 7.3, 2.1, 2.1, fol[6])
    # Core celestial glow + crisp top-left specular highlight
    c.rect(13, 6, 15, 8, gls[6])
    c.px(13, 6, wht[6])
    c.px(14, 6, wht[6])
    c.px(13, 7, wht[6])
    # Internal jade swirl highlight at bottom-right rim (subsurface translucency)
    c.px(17, 11, tel[5])
    c.px(18, 10, tel[5])

    # Crisp 1px binary-alpha floating qi light motes around the night-pearl
    for mx, my, mcol in ((6, 7, tel[5]), (25, 6, gls[6]), (9, 2, wht[6]), (22, 3, tel[4]), (5, 11, tel[3])):
        c.px(mx, my, mcol)

    # Moss tuft on stone pedestal corner
    c.moss_tuft(9, 43, 2)

    return c


# ---------------------------------------------------------------------------
# 8. mu-w03-tmb-chest — 32x32px (2x2, Class A)
# 옥쇄 잠금 고대 청동 보물 석함 — Engraved bronze-and-jade ancient relic
# chest encrusted with cavern moss.
# ---------------------------------------------------------------------------
def make_tmb_chest() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stn = R["stone"]
    ibu = R["ibushi"]
    cha = R["cha"]
    tel = R["teal"]
    fol = R["foliage"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(15.5, 27.0, 14.0, 2.8, kur[0])
    c.hline(4, 27, 29, kur[1])

    # --- Short Bronze Beast-Claw Feet (y=25..28) ---
    for fx in (4, 25):
        c.rect(fx, 25, fx + 2, 28, kur[0])
        c.px(fx + 1, 26, cha[6] if fx < 15 else cha[4])
        c.px(fx + 1, 27, tel[3])

    # --- Heavy Stone & Bronze Relic Coffer Body (x=3..28, y=15..26) ---
    c.rect(3, 15, 28, 26, kur[0])
    # Dark carved basalt wall panels (y=16..24)
    c.rect(4, 16, 27, 24, ibu[2])
    c.hline(4, 27, 16, kur[1])  # lid overhang shadow
    # Patinated verdigris-bronze corner posts & bottom rail
    c.rect(4, 16, 5, 25, tel[3])
    c.vline(4, 16, 24, cha[6])  # left top-left lit bronze trim
    c.rect(26, 16, 27, 25, tel[1])
    c.vline(26, 17, 24, cha[3])
    c.hline(4, 27, 25, cha[4])
    c.hline(5, 16, 25, cha[6])

    # Left & Right engraved Taotie bronze relief plaques on front face
    for px0, px1 in ((7, 11), (20, 24)):
        c.rect(px0, 18, px1, 23, kur[1])
        c.frame(px0, 18, px1, 23, tel[3])
        c.px(px0 + 1, 20, cha[6])
        c.px(px1 - 1, 20, cha[5])
        c.hline(px0 + 1, px1 - 1, 22, tel[4])

    # --- Chamfered 3/4 Stone-and-Bronze Coffer Lid (x=2..29, y=6..15) ---
    lid_pts = [(2, 14), (5, 6), (26, 6), (29, 14), (29, 15), (2, 15)]
    c.polygon(lid_pts, kur[0])
    # Wide visible 3/4 top lid plane (y=7..12)
    c.polygon([(4, 12), (6, 7), (25, 7), (27, 12)], ibu[4])
    c.hline(6, 22, 7, stn[6])  # crisp top-left stone bevel highlight
    c.hline(5, 24, 8, ibu[5])
    # Front chamfered bronze-trimmed lid lip (y=13..14)
    c.hline(3, 28, 13, cha[5])
    c.hline(3, 16, 13, cha[7])
    c.hline(3, 28, 14, tel[2])

    # Three Heavy Front-to-Back Bronze Straps crossing 3/4 lid top
    for sx in (6, 15, 24):
        c.rect(sx, 7, sx + 1, 14, tel[3])
        c.vline(sx, 7, 13, cha[6] if sx <= 15 else cha[4])
        c.px(sx, 7, cha[7])  # top specular rivet

    # Inlaid Jade Tablet strip on lid center (x=9..22, y=9..11)
    c.rect(9, 9, 13, 11, tel[4])
    c.px(10, 9, tel[5])
    c.rect(18, 9, 22, 11, tel[3])
    c.px(19, 9, tel[4])

    # --- Ornate Luminous Jade Lock Clasp (옥쇄, x=12..19, y=12..22) ---
    c.rect(12, 12, 19, 21, kur[0])
    # Bronze backing plate
    c.rect(13, 13, 18, 20, cha[5])
    c.hline(13, 17, 13, cha[7])
    # Carved pale-jade bi-disc & padlock bar in center
    c.ellipse(15.5, 17.0, 2.4, 2.4, tel[4])
    c.px(14, 16, wht[6])  # jade specular glint
    c.px(15, 15, fol[6])
    c.px(16, 16, tel[5])
    c.px(15, 17, kur[0])  # central bi-disc keyhole
    c.px(16, 17, kur[0])
    # Hanging jade tassel bead below lock
    c.px(15, 22, tel[5])
    c.px(16, 22, tel[3])

    # Encrusted cavern moss cushions on top-right lid & bottom-left corner
    c.moss_tuft(24, 8, 3)
    c.moss_tuft(26, 11, 2)
    c.moss_tuft(6, 24, 2)

    return c


# ---------------------------------------------------------------------------
# 9. mu-w03-tmb-skel — 32x32px (2x2, Class A)
# 가부좌 틀고 앉은 선인 유골·비급 — Weathered robed ancient hermit remains
# seated serenely beside a gleaming jade scroll.
# ---------------------------------------------------------------------------
def make_tmb_skel() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    strw = R["straw"]
    crm = R["cream"]
    kin = R["kinari"]
    kaw = R["kawara"]
    til = R["tile"]
    tel = R["teal"]
    gls = R["glass"]
    cha = R["cha"]
    red = R["red"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(15.5, 26.5, 13.8, 3.8, kur[0])

    # --- Weathered Woven Straw Meditation Cushion (포단, x=2..23, y=22..29) ---
    c.ellipse(12.5, 25.5, 10.5, 3.5, kur[0])
    c.ellipse(12.5, 25.2, 9.5, 2.6, strw[2])
    c.ellipse(12.2, 24.8, 8.2, 2.0, strw[3])
    for wx in range(5, 20, 2):
        c.px(wx, 25, strw[4] if wx < 13 else strw[1])

    # --- Seated Ancient Hermit in Lotus Posture (x=4..21, y=3..26) ---
    # Crossed Lotus Knees & Tattered Faded-Indigo Daoist Robes (x=4..21, y=19..26)
    c.polygon([(4, 23), (7, 19), (18, 19), (21, 23), (19, 26), (6, 26)], kur[0])
    c.polygon([(5, 23), (8, 20), (17, 20), (20, 23), (18, 25), (7, 25)], kaw[3])
    # Top-left highlight on left knee drapery
    c.polygon([(5, 23), (8, 20), (12, 21), (10, 24), (6, 24)], til[4])
    c.hline(7, 10, 20, til[5])
    # Deep folds on right knee
    c.polygon([(14, 21), (18, 20), (20, 23), (18, 25), (13, 24)], kaw[2])
    c.line(10, 22, 15, 24, kur[1])

    # Upper Robed Shoulders & Open Collar (x=6..19, y=11..20)
    c.polygon([(6, 19), (7, 13), (10, 11), (15, 11), (18, 13), (19, 19)], kur[0])
    # Left shoulder 3/4 top plane (lit)
    c.polygon([(7, 18), (8, 13), (11, 12), (11, 19)], til[4])
    c.hline(8, 10, 12, til[5])
    # Right shoulder (shaded)
    c.polygon([(14, 12), (17, 13), (18, 18), (14, 19)], kaw[2])

    # Exposed ribcage / collarbone inside open V-collar (x=11..14, y=12..18)
    c.rect(11, 12, 14, 18, kur[0])
    c.vline(12, 12, 17, kin[3])  # spine/sternum
    for ry in (13, 15, 17):
        c.px(11, ry, crm[5])
        c.px(13, ry, kin[4])
        c.px(14, ry, kin[2])
    # Crossed faded crimson inner sash at waist (y=18..19)
    c.hline(9, 16, 19, red[2])
    c.px(10, 19, red[3])

    # Skeletal Hands resting serenely in meditation mudra on lap (x=10..15, y=20..22)
    c.rect(10, 20, 15, 21, crm[4])
    c.px(11, 20, crm[6])
    c.px(13, 20, crm[5])
    c.px(12, 21, kin[2])

    # --- 3/4 Bowed Ancient Skull with Intact Daoist Topknot Hairpin (x=8..17, y=3..12) ---
    # White hair bun / topknot remnant on crown (x=11..14, y=3..5)
    c.rect(11, 3, 14, 5, kur[0])
    c.rect(12, 3, 13, 4, wht[4])
    # Gleaming jade hairpin still skewering the topknot (x=9..16, y=4)
    c.hline(9, 16, 4, kur[0])
    c.px(9, 4, tel[5])
    c.px(10, 4, tel[4])
    c.px(15, 4, cha[6])
    c.px(16, 4, cha[7])

    # 3/4 Cranium dome (cx=12.5, cy=8.2, rx=4.0, ry=3.6)
    c.ellipse(12.5, 8.2, 4.2, 3.8, kur[0])
    c.ellipse(12.5, 8.0, 3.2, 2.9, crm[4])
    # Lit top-left skull dome
    c.hline(11, 13, 6, crm[6])
    c.hline(10, 14, 7, crm[5])
    c.px(10, 8, crm[5])
    # Dark non-black eye sockets & nasal cavity (y=9..10, slightly bowed forward)
    c.rect(10, 9, 11, 10, kur[0])
    c.rect(14, 9, 15, 10, kur[0])
    c.px(12, 10, kur[1])
    # Cheekbones & jaw + wispy silver-white beard remnant (y=11..14)
    c.hline(11, 14, 11, kin[4])
    c.px(12, 12, wht[5])
    c.px(13, 13, wht[4])

    # Moss tuft creeping onto lower robe fold
    c.moss_tuft(6, 24, 2)

    # --- Gleaming Jade Martial-Arts Secret Scroll (비급, x=20..29, y=20..28) ---
    # Resting angled in 3/4 on a flat stone slab beside the master
    c.polygon([(20, 24), (25, 20), (29, 23), (24, 28)], kur[0])
    # Scroll cylinder body in luminous pale-jade / celadon silk
    c.line(22, 24, 26, 21, wht[6])  # brilliant top-left jade sheen
    c.line(23, 25, 27, 22, tel[5])
    c.line(24, 26, 28, 23, tel[4])
    c.px(21, 24, gls[6])
    # Golden-bronze scroll end-rods (knobs at both ends)
    c.px(25, 20, cha[7])
    c.px(29, 23, cha[5])
    c.px(21, 25, cha[7])
    c.px(24, 27, cha[5])
    # Crimson silk binding cord around scroll waist with glowing qi mote
    c.line(24, 23, 26, 24, red[3])
    c.px(25, 23, red[4])
    # 1px floating jade-qi sparkle above the secret manual
    c.px(26, 18, tel[5])
    c.px(28, 19, wht[6])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w03-tmb-trap — 32x32px (2x2, Class C, decal)
# 바닥 기관 압력판·화살 구멍 석판(바닥) — Walkable recessed square ancient
# stone trigger plate bordered by carved bronze trim.
# ---------------------------------------------------------------------------
def make_tmb_trap() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    ibu = R["ibushi"]
    cha = R["cha"]
    tel = R["teal"]
    mos = R["moss"]

    # Class C walkable floor decal: flush chamfered outer stone curb, zero drop shadow!
    c.rect(1, 1, 30, 30, kur[1])
    # Chipped outer corner pixels for organic cave floor integration
    for cx0, cy0 in ((1, 1), (30, 1), (1, 30), (30, 30)):
        c.px(cx0, cy0, None)

    # Outer stone curb rim (x=2..29, y=2..29) lit from top-left
    c.rect(2, 2, 29, 29, flg[3])
    c.hline(2, 28, 2, flg[5])
    c.vline(2, 2, 28, flg[4])
    c.hline(3, 29, 29, flg[1])
    c.vline(29, 3, 29, flg[1])
    # Masonry joint notches on outer stone curb
    for m in (10, 21):
        c.px(m, 2, kur[1])
        c.px(m, 29, kur[1])
        c.px(2, m, kur[1])
        c.px(29, m, kur[1])

    # --- Carved Patinated Bronze Border Trim (x=4..27, y=4..27) ---
    c.rect(4, 4, 27, 27, tel[2])
    c.frame(4, 4, 27, 27, cha[4])
    c.hline(4, 26, 4, cha[6])
    c.vline(4, 4, 26, cha[5])
    # Alternating bronze & verdigris fretwork studs along trim
    for k in range(6, 26, 3):
        c.px(k, 5, cha[6])
        c.px(k + 1, 5, tel[4])
        c.px(k, 26, cha[3])
        c.px(5, k, cha[5])
        c.px(26, k, tel[3])
    # Corner bronze rivets
    for rx, ry in ((5, 5), (26, 5), (5, 26), (26, 26)):
        c.px(rx, ry, cha[7] if (rx + ry < 35) else cha[4])

    # --- Deep Mechanical Trigger Gap & Recessed Stone Pressure Plate (x=6..25, y=6..25) ---
    # 1px dark mechanical drop-gap all around the movable trigger plate
    c.frame(6, 6, 25, 25, kur[0])
    # Depressed stone trigger slab (x=7..24, y=7..24)
    c.rect(7, 7, 24, 24, stn[2])
    # Recessed cast shadow along top & left inside edges (proves plate is sunken!)
    c.hline(7, 24, 7, kur[1])
    c.vline(7, 7, 24, kur[1])
    # Subtle top-left-to-bottom-right stone surface variation + bottom-right rim catch-light
    c.rect(8, 8, 17, 17, stn[3])
    c.hline(8, 24, 24, ibu[4])
    c.vline(24, 8, 24, ibu[3])

    # Engraved diagonal X-channels & central bronze-inlaid lotus trigger seal
    c.line(8, 8, 23, 23, kur[1])
    c.line(23, 8, 8, 23, kur[1])
    # Central ancient trigger medallion (x=13..18, y=13..18)
    c.rect(13, 13, 18, 18, kur[1])
    c.frame(13, 13, 18, 18, cha[4])
    c.hline(13, 17, 13, cha[6])
    c.rect(14, 14, 17, 17, tel[2])
    c.rect(15, 15, 16, 16, tel[4])
    c.px(15, 15, tel[5])

    # --- Four Dart / Arrow Firing Nozzle Holes in Plate Quadrants ---
    for hx, hy in ((10, 10), (21, 10), (10, 21), (21, 21)):
        # Beveled bronze nozzle collar (3x3 / 4x4 octagonal ring)
        c.rect(hx - 1, hy - 1, hx + 2, hy + 2, cha[3])
        c.px(hx - 1, hy - 1, tel[3])
        c.px(hx + 2, hy - 1, tel[2])
        c.px(hx - 1, hy + 2, tel[2])
        c.px(hx + 2, hy + 2, cha[5])  # bottom-right inner rim catch-light
        c.px(hx + 1, hy + 2, cha[6])
        # Deep dark firing bore (2x2)
        c.rect(hx, hy, hx + 1, hy + 1, kur[0])

    # Tiny flat moss flecks nestled into stone curb seams (walkable flat)
    c.px(3, 8, mos[2])
    c.px(3, 9, mos[3])
    c.px(27, 28, mos[2])
    c.px(28, 27, mos[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w03-tmb-swd", 3, 3, "Class B", make_tmb_swd),
    ("mu-w03-tmb-wall", 4, 3, "Class A", make_tmb_wall),
    ("mu-w03-tmb-sar", 3, 2, "Class A", make_tmb_sar),
    ("mu-w03-tmb-door", 4, 4, "Class A", make_tmb_door),
    ("mu-w03-tmb-stat", 3, 4, "Class A", make_tmb_stat),
    ("mu-w03-tmb-mech", 2, 2, "Class A", make_tmb_mech),
    ("mu-w03-tmb-lamp", 2, 3, "Class A", make_tmb_lamp),
    ("mu-w03-tmb-chest", 2, 2, "Class A", make_tmb_chest),
    ("mu-w03-tmb-skel", 2, 2, "Class A", make_tmb_skel),
    ("mu-w03-tmb-trap", 2, 2, "Class C (decal)", make_tmb_trap),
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
    cell_w, cell_h = 312, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu03_cliff_pavilion_alchemy_tomb - Batch mu03_b03 Sword Mound & Immortal Grotto (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
