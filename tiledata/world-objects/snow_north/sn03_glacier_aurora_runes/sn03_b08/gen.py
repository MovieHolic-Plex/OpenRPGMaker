#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN03 batch sn03_b08.

Slug: sn03_glacier_aurora_runes / Batch: sn03_b08
Title: 설원 전사 무덤·돌배 매장지·방패 묘비·전사 추모 화로 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_NAME = "sn03_b08"
BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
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
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_standing_stone(c: Canvas, cx: int, bot_y: int, w: int, h: int, snow_cap: bool = True) -> None:
    """Helper for weathered upright Nordic granite monolith in 3/4 view."""
    st = R["stone"]
    wh = R["white"]
    ms = R["moss"]
    x0 = cx - w // 2
    x1 = x0 + w - 1
    y0 = bot_y - h + 1
    # Tapered stone body
    c.poly([(x0 + 1, y0), (x1 - 1, y0), (x1, y0 + 3), (x1, bot_y), (x0, bot_y), (x0, y0 + 3)], st[3])
    # Left lit bevel & right dark bevel
    c.vline(x0, y0 + 3, bot_y, st[4])
    if w >= 5:
        c.vline(x0 + 1, y0 + 1, bot_y, st[4])
    c.vline(x1, y0 + 3, bot_y, st[1])
    # Base moss & snow cap
    c.hline(x0, x1 - 1, bot_y, ms[2])
    if snow_cap:
        c.hline(x0 + 1, x1 - 1, y0, wh[6])
        c.hline(x0, x1 - 1, y0 + 1, wh[5])


# ---------------------------------------------------------------------------
# 1. sn-w03-grv-shp (5x3 = 80x48, Class B)
# Boat-shaped ring of upright snow-dusted standing stones outlining an ancient Viking grave.
# ---------------------------------------------------------------------------
def make_grv_shp() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    st = R["stone"]
    fl_s = R["flagstone"]
    ms = R["moss"]
    wh = R["white"]
    cw = R["coolwhite"]
    sl = R["steel"]
    ch = R["cha"]
    tl = R["teal"]
    ink = R["ink"]

    # Pointed Viking longship-shaped gravel, moss & snow grave bed (x=5..74, y=15..41)
    ship_bed = [
        (5, 28), (15, 20), (28, 17), (51, 17), (64, 20),
        (74, 28), (64, 37), (51, 40), (28, 40), (15, 37),
    ]
    c.poly(ship_bed, fl_s[1])
    inner_bed = [
        (9, 28), (17, 22), (29, 19), (50, 19), (62, 22),
        (70, 28), (62, 35), (50, 38), (29, 38), (17, 35),
    ]
    c.poly(inner_bed, fl_s[2])

    # Raised central snow-and-turf burial mound inside the stone ship hull
    c.ellipse(39.5, 28.5, 20.0, 6.2, ms[2])
    c.ellipse(39.5, 27.8, 18.0, 5.2, cw[3])
    c.ellipse(38.5, 27.0, 15.0, 4.0, wh[5])
    c.hline(28, 49, 25, wh[6])
    # Ancient weathered sword & shield boss laid horizontally atop the central mound
    c.hline(31, 48, 28, sl[3])
    c.hline(32, 47, 27, sl[5])
    c.vline(33, 25, 30, ch[5])  # Crossguard
    c.px(31, 27, ch[6])         # Pommel

    # Back gunwale row of upright standing stones (drawn behind central mound edge)
    back_stones = [
        (16, 22, 5, 11),
        (25, 20, 5, 11),
        (35, 19, 6, 12),
        (44, 19, 6, 12),
        (54, 20, 5, 11),
        (63, 22, 5, 11),
    ]
    for sx, by, sw, sh in back_stones:
        draw_standing_stone(c, sx, by, sw, sh)

    # Towering Prow Stem-Stone (left, x=7) & Towering Stern Post-Stone (right, x=72)
    draw_standing_stone(c, 7, 30, 6, 22)
    # Carved dragon-prow notch & rune on stem stone
    c.vline(7, 15, 24, tl[3])
    draw_standing_stone(c, 72, 30, 6, 22)
    c.vline(72, 15, 24, tl[3])

    # Front gunwale row of upright standing stones (drawn in foreground for 3/4 depth!)
    front_stones = [
        (15, 37, 5, 12),
        (25, 40, 5, 12),
        (35, 42, 6, 13),
        (44, 42, 6, 13),
        (54, 40, 5, 12),
        (64, 37, 5, 12),
    ]
    for sx, by, sw, sh in front_stones:
        draw_standing_stone(c, sx, by, sw, sh)
        c.ellipse(sx, by + 1.0, 3.2, 1.1, wh[5])

    c.outline_silhouette(ink[0])

    # Faint glowing memorial runes on prow, stern, and midship stones
    for rx, ry in ((7, 17), (7, 20), (72, 17), (72, 20), (35, 35), (44, 35)):
        c.px(rx, ry, tl[5])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w03-grv-mnd (4x3 = 64x48, Class B)
# Grass-and-snow covered burial barrow crowned with a weathered standing rune stone.
# ---------------------------------------------------------------------------
def make_grv_mnd() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    kr = R["kuro"]
    ms = R["moss"]
    sr = R["straw"]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    fl = R["foliage"]
    ink = R["ink"]

    # Barrow mound outer stone curb ring (y=30..43)
    c.ellipse(31.5, 35.5, 26.5, 8.2, st[1])
    # Dome of the grass-moss-and-snow burial barrow (y=17..41)
    c.ellipse(31.5, 33.0, 24.5, 9.5, ms[2])
    c.ellipse(31.5, 29.5, 22.0, 10.5, ms[3])
    # Tundra winter grass tufts peeking out on lower-right slope
    for gx, gy in ((42, 33), (46, 31), (48, 35), (15, 34), (19, 36)):
        c.px(gx, gy, sr[3])
        c.px(gx, gy - 1, sr[4])

    # Thick sculpted snow blanket covering top & upper-left of barrow!
    c.ellipse(29.5, 25.5, 19.5, 8.2, cw[4])
    c.ellipse(28.5, 24.0, 17.0, 6.8, wh[5])
    c.ellipse(26.0, 22.5, 12.5, 4.8, wh[6])

    # Fitted granite curb-stones ringing the front perimeter of the barrow
    for cx_k, cy_k in ((9, 36), (14, 39), (20, 41), (43, 41), (49, 39), (54, 36)):
        c.chamfer_rect(cx_k - 2, cy_k - 2, cx_k + 2, cy_k + 1, 1, st[3])
        c.hline(cx_k - 1, cx_k + 1, cy_k - 2, wh[5])

    # Small sealed granite chamber lintel threshold at front center of barrow (x=25..38, y=31..42)
    c.rect(25, 32, 38, 42, st[2])
    c.rect(28, 34, 35, 42, kr[1])  # Dark sealed slab
    c.chamfer_rect(24, 30, 39, 33, 1, st[4])
    c.hline(25, 38, 30, wh[6])
    c.vline(31, 36, 40, tl[3])     # Seal rune on tomb door

    # Weathered Standing Rune Monolith crowning the apex of the barrow (x=27..36, y=4..22)
    c.poly([(29, 4), (34, 4), (36, 9), (36, 22), (27, 22), (27, 8)], st[3])
    c.vline(27, 8, 22, st[5])
    c.vline(28, 6, 22, st[4])
    c.vline(35, 9, 22, st[2])
    c.vline(36, 9, 22, st[1])
    # Snow cap on monolith crown & base drift
    c.poly([(28, 6), (30, 4), (34, 4), (33, 7)], wh[6])
    c.ellipse(31.5, 22.2, 5.8, 1.6, wh[6])

    c.outline_silhouette(ink[0])

    # Glowing Norse rune inscription on crowning stone
    for ry in (9, 12, 15, 18):
        c.px(31, ry, tl[5])
        c.px(32, ry + 1, fl[6])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w03-grv-shd (2x3 = 32x48, Class A)
# Snow-dusted grave mound marked by an upright iron broadsword, cracked shield, and helm.
# ---------------------------------------------------------------------------
def make_grv_shd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    sl = R["steel"]
    ch = R["cha"]
    rd = R["red"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Snow-and-cobble warrior grave mound (y=31..44)
    c.ellipse(15.5, 39.0, 11.5, 5.0, st[2])
    c.ellipse(15.5, 37.8, 10.2, 4.2, cw[3])
    c.ellipse(14.5, 37.0, 8.8, 3.4, wh[5])
    # Exposed grave cobbles along front rim
    for gx, gy in ((7, 41), (11, 43), (16, 43), (21, 42), (24, 40)):
        c.rect(gx, gy, gx + 2, gy + 1, st[3])
        c.px(gx, gy, st[5])

    # Upright Viking iron broadsword planted into the mound (x=15..16, y=10..36)
    c.rect(15, 11, 16, 36, sl[4])
    c.vline(15, 11, 36, sl[6])
    c.vline(16, 11, 36, sl[2])
    # Broad bronze crossguard (y=15..16)
    c.hline(11, 20, 15, ch[6])
    c.hline(11, 20, 16, ch[4])

    # Battle-worn Viking Iron Spectacle Helm resting over the sword pommel (x=12..19, y=4..12)
    c.ellipse(15.5, 8.5, 4.0, 3.8, sl[3])
    c.ellipse(14.8, 7.5, 3.0, 2.6, sl[5])
    # Bronze brow band & nasal guard
    c.hline(12, 19, 9, ch[5])
    c.vline(15, 9, 12, sl[5])
    c.px(13, 10, ink[0])
    c.px(17, 10, ink[0])
    # Snow cap on top of helm
    c.hline(13, 17, 5, wh[6])
    c.px(14, 6, wh[5])

    # Cracked Battle Shield leaning against sword base (x=9..21, y=21..35)
    cx, cy = 16.5, 28.5
    c.ellipse(cx, cy, 6.2, 6.5, sl[3])
    c.ellipse(cx, cy, 5.0, 5.3, rd[2])
    # Painted yellow-ochre Norse swirl quadrants
    c.poly([(16, 24), (20, 26), (16, 28)], yl[4])
    c.poly([(16, 29), (12, 31), (16, 33)], yl[3])
    # Central iron shield boss
    c.ellipse(cx, cy, 1.8, 1.8, sl[5])
    # Diagonal battle-axe crack splitting the shield!
    c.line(13, 24, 19, 33, ink[0])
    # Snow resting at bottom of leaning shield
    c.ellipse(16.0, 35.5, 5.5, 1.4, wh[6])

    c.outline_silhouette(ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w03-grv-stn (2x3 = 32x48, Class A)
# Arched weathered granite headstone carved with Norse cross knotwork and snow cap.
# ---------------------------------------------------------------------------
def make_grv_stn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    ms = R["moss"]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    ink = R["ink"]

    # Granite plinth base & snowdrift (y=36..44)
    c.chamfer_rect(5, 38, 26, 44, 1, st[2])
    c.chamfer_rect(6, 37, 24, 42, 1, st[4])
    c.hline(7, 22, 37, st[5])

    # 3/4 Arched Granite Headstone Body (front face x=8..21, right 3D side x=22..23, y=6..38)
    # Right 3D thickness bevel
    c.ellipse(16.5, 13.5, 7.5, 7.5, st[1])
    c.rect(21, 13, 23, 38, st[1])
    # Front granite stele face
    c.ellipse(14.5, 13.5, 6.8, 7.2, st[3])
    c.rect(8, 13, 21, 38, st[3])
    c.vline(8, 13, 37, st[5])
    c.vline(9, 11, 37, st[4])

    # Carved Recessed Norse Ringed Wheel-Cross & Knotwork on front face
    c.ellipse_ring(14.5, 16.5, 4.5, 4.5, st[1], 36)
    c.vline(14, 11, 34, st[1])
    c.vline(15, 11, 34, st[2])
    c.hline(10, 19, 16, st[1])
    c.hline(10, 19, 17, st[2])
    # Interlace knot highlights around cross center
    c.frame(13, 15, 16, 18, st[5])
    for ky in (22, 25, 28, 31):
        c.px(13, ky, st[5])
        c.px(16, ky + 1, st[5])

    # Cold tundra moss patches creeping up lower headstone
    for mx, my in ((9, 36), (10, 35), (9, 34), (19, 36), (20, 35), (20, 33), (18, 37)):
        c.px(mx, my, ms[3] if (mx + my) % 2 == 0 else ms[2])

    # Thick white snow cap perched atop the arched crown & base snowdrifts
    c.poly([(8, 12), (11, 6), (19, 6), (22, 10), (19, 11), (14, 9), (10, 12)], wh[5])
    c.hline(11, 18, 6, wh[6])
    c.hline(10, 16, 7, wh[6])
    c.ellipse(9.5, 42.8, 4.5, 1.5, wh[5])
    c.ellipse(21.5, 43.0, 4.0, 1.4, cw[4])

    c.outline_silhouette(ink[0])
    c.px(14, 16, tl[4])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w03-grv-brz (2x2 = 32x32, Class B)
# Low stone memorial fire bowl flickering warmly in the dark snow.
# ---------------------------------------------------------------------------
def make_grv_brz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    kr = R["kuro"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Snow-ringed granite memorial plinth (y=21..28)
    c.ellipse(15.5, 25.5, 11.5, 3.0, cw[2])
    c.chamfer_rect(6, 22, 25, 27, 2, st[2])
    c.hline(8, 23, 22, st[4])

    # Squat carved stone fire bowl (y=14..23)
    c.poly([(5, 16), (26, 16), (23, 23), (8, 23)], kr[2])
    c.poly([(6, 16), (15, 17), (14, 22), (8, 22)], st[3])
    # Carved memorial notches on bowl front
    for rx in (10, 14, 17, 21):
        c.vline(rx, 19, 21, ch[5])

    # Top 3/4 rim of stone fire basin (warmly lit from inside!)
    c.ellipse(15.5, 15.5, 10.5, 3.2, st[4])
    c.ellipse(15.5, 15.5, 8.2, 2.2, kr[0])
    # Warm firelight reflection on inner stone rim
    c.hline(9, 22, 17, ch[5])
    c.hline(11, 20, 13, ch[4])

    # Glowing charcoal & Eternal Memorial Flame (y=4..16)
    c.ellipse(15.5, 15.8, 6.5, 1.5, rd[2])
    # Outer crimson flame tongues
    c.poly([(10, 15), (12, 9), (15, 4), (17, 8), (20, 7), (21, 15)], rd[3])
    # Mid rich amber-orange flame
    c.poly([(11, 15), (13, 10), (15, 6), (17, 10), (19, 9), (19, 15)], og[4])
    # Inner bright golden-white core
    c.poly([(13, 15), (15, 8), (17, 12), (17, 15)], og[5])

    # Snow drifts around base plinth
    c.ellipse(8.0, 27.0, 3.8, 1.3, wh[5])
    c.ellipse(23.0, 27.0, 3.5, 1.3, wh[4])

    c.outline_silhouette(ink[0])

    # Crisp glowing flame core & floating ember sparks post-outline
    c.vline(15, 11, 15, yl[5])
    c.px(15, 13, wh[6])
    c.px(13, 5, og[5])
    c.px(18, 4, rd[4])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w03-grv-sar (4x2 = 64x32, Class B)
# Heavy frosted granite sarcophagus bearing a carved recumbent sword relief on its lid.
# ---------------------------------------------------------------------------
def make_grv_sar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    fl_s = R["flagstone"]
    sl = R["steel"]
    ms = R["moss"]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    ink = R["ink"]

    # Stepped granite plinth base (x=4..59, y=23..28)
    c.chamfer_rect(4, 23, 59, 28, 1, st[1])
    c.chamfer_rect(5, 23, 58, 26, 1, st[3])
    c.hline(6, 57, 23, st[4])

    # Sarcophagus chest front elevation (x=6..57, y=15..23)
    c.rect(6, 15, 57, 23, st[2])
    c.vline(6, 15, 23, st[4])
    c.vline(57, 15, 23, st[0])
    # Three recessed carved Norse knotwork panels along front wall
    for px0, px1 in ((10, 22), (26, 37), (41, 53)):
        c.rect(px0, 17, px1, 21, st[1])
        c.hline(px0, px1, 21, st[3])
        for kx in range(px0 + 1, px1, 3):
            c.px(kx, 18, st[4])
            c.px(kx + 1, 19, st[3])
    # Subtle moss in lower stone joints
    c.px(24, 22, ms[2])
    c.px(39, 22, ms[2])

    # Overhanging heavy beveled granite lid (3/4 top plane x=5..58, y=6..15)
    c.chamfer_rect(5, 6, 58, 15, 2, st[4])
    c.chamfer_rect(7, 7, 56, 13, 1, st[5])
    c.hline(7, 55, 6, st[6])
    c.hline(5, 58, 14, st[2])
    c.hline(5, 58, 15, st[1])

    # Sculpted Recumbent Viking Broadsword & Shield Boss in high relief on the top lid!
    # Pommel & grip (left x=12..19)
    c.rect(12, 9, 13, 11, st[6])
    c.hline(14, 18, 10, fl_s[4])
    # Winged crossguard (x=19..20, y=8..12)
    c.vline(19, 8, 12, st[6])
    c.vline(20, 8, 12, st[2])
    # Long recumbent blade relief (x=21..50, y=9..11)
    c.hline(21, 50, 9, st[6])
    c.hline(21, 51, 10, sl[5])
    c.hline(21, 50, 11, st[2])

    # Snow drifts piled on upper-left lid & bottom corners
    c.poly([(5, 11), (7, 6), (18, 6), (16, 9), (10, 11)], wh[5])
    c.hline(8, 16, 6, wh[6])
    c.ellipse(10.0, 27.5, 5.5, 1.3, wh[5])
    c.ellipse(52.0, 27.5, 5.0, 1.3, cw[4])

    c.outline_silhouette(ink[0])
    c.px(31, 19, tl[4])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w03-grv-crn (2x2 = 32x32, Class B)
# Small pile of memorial cobbles adorned with frost-rimmed evergreen sprigs and red ribbon.
# ---------------------------------------------------------------------------
def make_grv_crn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    kr = R["kuro"]
    fl = R["foliage"]
    gr = R["green"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    # Snow bed under cairn
    c.ellipse(15.5, 26.5, 11.0, 2.8, cw[3])
    c.ellipse(14.5, 26.2, 9.5, 2.2, wh[5])

    # Stacked pyramidal memorial cairn cobbles (bottom tier -> apex)
    cobbles = [
        # Bottom tier
        (9.5, 24.0, 3.8, 2.4, st[2], st[4]),
        (16.0, 24.5, 4.0, 2.5, kr[3], st[4]),
        (22.0, 24.0, 3.6, 2.3, kr[2], st[3]),
        # Second tier
        (11.5, 20.0, 3.5, 2.3, st[3], st[5]),
        (18.5, 20.2, 3.6, 2.3, st[2], st[4]),
        # Third tier
        (13.0, 16.0, 3.2, 2.1, st[3], st[5]),
        (18.0, 16.2, 2.8, 2.0, kr[3], st[4]),
        # Fourth tier
        (15.5, 12.2, 3.0, 2.0, st[4], st[6]),
        # Apex stone
        (15.5, 8.8, 2.2, 1.8, st[4], wh[5]),
    ]
    for cx, cy, rx, ry, base_c, hi_c in cobbles:
        c.ellipse(cx, cy, rx, ry, base_c)
        c.ellipse(cx - 0.6, cy - 0.6, rx * 0.65, ry * 0.65, hi_c)
    # Snow caps on apex & left shoulder stones
    c.hline(14, 16, 7, wh[6])
    c.hline(9, 11, 18, wh[5])

    # Frost-rimmed evergreen spruce sprigs laid across the lower-front cairn!
    c.line(9, 25, 21, 21, gr[2])
    c.line(10, 22, 22, 24, fl[2])
    for ex, ey in ((10, 24), (12, 23), (14, 22), (18, 22), (20, 23), (22, 24), (19, 21)):
        c.rect(ex, ey, ex + 1, ey + 1, gr[3])
        c.px(ex, ey, fl[5])

    # Crimson-red memorial ribbon bow & trailing tails (x=14..18, y=21..27)
    c.rect(15, 22, 17, 23, rd[4])
    c.px(14, 21, rd[3])
    c.px(18, 21, rd[3])
    c.line(15, 24, 13, 27, rd[3])
    c.line(17, 24, 19, 27, rd[4])
    c.px(16, 22, rd[5])

    c.outline_silhouette(ink[0])
    # Tiny frost rime glints on evergreen tips
    c.px(11, 23, wh[6])
    c.px(20, 22, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w03-grv-gat (4x4 = 64x64, Class A)
# Tall wrought-iron Nordic cemetery gate framed by snow-capped granite pillars.
# ---------------------------------------------------------------------------
def make_grv_gat() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ink = R["ink"]

    # Overhead Wrought-Iron Archway spanning between pillars (x=16..47, y=5..21)
    for x in range(16, 48):
        dx = (x - 31.5) / 16.0
        arch_top = int(round(7 + 7 * (dx * dx)))
        arch_bot = arch_top + 5
        c.px(x, arch_top, sl[4])
        c.px(x, arch_top + 1, kr[2])
        c.px(x, arch_bot, kr[2])
        if x % 3 == 0:
            c.vline(x, arch_top + 1, arch_bot, kr[3])
        if x % 4 == 0:
            # Spear finials along top of arch
            c.vline(x, arch_top - 2, arch_top, sl[5])
    # Central iron Norse cross finial at apex of arch (x=30..33, y=3..8)
    c.vline(31, 3, 8, sl[5])
    c.vline(32, 3, 8, kr[3])
    c.hline(29, 34, 5, sl[5])

    # Double Wrought-Iron Cemetery Gate Doors (x=17..46, y=21..56) — transparent gaps between bars!
    # Horizontal iron rails
    for ry in (22, 38, 53):
        c.hline(17, 30, ry, sl[3])
        c.hline(33, 46, ry, sl[3])
    # Vertical iron pickets with spearhead tips
    for bx in (18, 21, 24, 27, 30, 33, 36, 39, 42, 45):
        top_p = 18 if bx in (24, 27, 30, 33, 36, 39) else 20
        c.vline(bx, top_p, 55, kr[2])
        c.px(bx, top_p, sl[5])
        if bx in (30, 33):
            c.vline(bx, 18, 56, sl[3])
    # Central iron ring latch
    c.frame(29, 36, 34, 40, sl[4])

    # Left & Right Snow-Capped Granite Pillars (x=5..16 and x=47..58, y=13..59)
    for px0, px1 in ((5, 16), (47, 58)):
        # Plinth base
        c.chamfer_rect(px0 - 1, 53, px1 + 1, 59, 1, st[2])
        c.hline(px0, px1, 53, st[4])
        # Shaft
        c.rect(px0, 18, px1, 53, st[3])
        c.vline(px0, 18, 53, st[5])
        c.vline(px1, 18, 53, st[1])
        c.vline(px1 - 1, 18, 53, st[2])
        # Recessed carved cross panel on pillar front
        c.rect(px0 + 3, 24, px1 - 3, 47, st[2])
        cx_p = (px0 + px1) // 2
        c.vline(cx_p, 27, 44, st[1])
        c.hline(px0 + 4, px1 - 4, 32, st[1])
        c.px(cx_p, 32, st[5])
        # Overhanging stone cornice & snow-draped cap (y=12..18)
        c.chamfer_rect(px0 - 1, 14, px1 + 1, 18, 1, st[4])
        c.poly([(px0 - 1, 16), (px0 + 2, 12), (px1 - 2, 12), (px1 + 1, 16)], wh[5])
        c.hline(px0 + 2, px1 - 2, 12, wh[6])
        c.hline(px0 + 1, px1 - 3, 13, wh[6])
        # Small icicle dripping from cornice
        c.vline(px0 + 2, 18, 21, gl[5])
        # Basal snowdrift
        c.ellipse(cx_p, 58.8, 5.8, 1.8, wh[5])

    # Small wrought-iron wall lanterns mounted on inner pillar faces (y=25..31)
    for lx in (17, 46):
        c.hline(16, 18, 25, kr[2]) if lx == 17 else c.hline(45, 47, 25, kr[2])
        c.rect(lx - 1, 26, lx + 1, 30, kr[2])

    c.outline_silhouette(ink[0])

    # Warm amber lantern glows post-outline
    for lx in (17, 46):
        c.rect(lx, 27, lx, 29, og[5])
        c.px(lx, 28, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w03-grv-urn (3x3 = 48x48, Class A)
# Small vaulted frosted stone columbarium niche holding memorial candles.
# ---------------------------------------------------------------------------
def make_grv_urn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    kr = R["kuro"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ink = R["ink"]

    # Stepped frosted granite plinth altar (x=6..41, y=34..44)
    c.chamfer_rect(6, 38, 41, 44, 1, st[2])
    c.chamfer_rect(7, 34, 40, 39, 1, st[3])
    c.hline(8, 39, 34, st[5])

    # Main stone shrine body & side carved pilasters (x=9..38, y=15..34)
    c.rect(9, 15, 38, 34, st[3])
    c.rect(9, 16, 13, 34, st[4])
    c.vline(9, 16, 34, st[5])
    c.rect(34, 16, 38, 34, st[2])
    c.vline(38, 16, 34, st[1])

    # Deep Arched Columbarium Niche (x=15..32, y=17..33)
    c.ellipse(23.5, 22.0, 8.8, 5.5, st[1])
    c.rect(15, 22, 32, 33, st[1])
    c.ellipse(23.5, 22.5, 7.5, 4.5, ink[0])
    c.rect(16, 22, 31, 33, ink[0])
    # Warm stone sill floor inside niche
    c.hline(15, 32, 33, ch[4])

    # Bronze memorial urn in center of niche + 3 memorial vigil candles
    c.ellipse(23.5, 29.0, 3.0, 3.2, ch[4])
    c.ellipse(23.0, 28.5, 2.0, 2.2, ch[6])
    c.hline(22, 25, 25, og[4])
    # Three flickering memorial candles inside niche (x=18, 28, 30)
    for cx_c, h_c in ((18, 29), (28, 30), (20, 31)):
        c.vline(cx_c, h_c, 32, wh[5])

    # Pitched Vaulted Stone Roof blanketed in thick snow & icicles (x=6..41, y=5..17)
    c.poly([(6, 16), (23, 5), (24, 5), (41, 16), (39, 18), (24, 9), (8, 18)], st[2])
    # Thick snow blanket draped over pitched roof
    c.poly([(6, 15), (23, 5), (24, 5), (41, 15), (37, 16), (24, 8), (10, 16)], wh[5])
    c.line(7, 14, 23, 5, wh[6])
    c.line(8, 14, 23, 6, wh[6])
    # Hanging icicles under roof eaves
    for ix, ilen in ((8, 3), (11, 2), (36, 2), (39, 4)):
        c.vline(ix, 17, 17 + ilen, gl[5])
        c.px(ix, 17, wh[6])

    # Snow piles on altar ledge & ground corners
    c.ellipse(11.0, 34.5, 3.5, 1.2, wh[6])
    c.ellipse(10.5, 43.2, 5.0, 1.5, wh[5])
    c.ellipse(36.5, 43.2, 4.5, 1.4, cw[4])

    c.outline_silhouette(ink[0])

    # Candle flames glowing warmly inside dark niche
    for cx_c, fy in ((18, 28), (28, 29), (20, 30)):
        c.px(cx_c, fy, og[5])
        c.px(cx_c, fy - 1, og[3])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w03-grv-ltn (1x3 = 16x48, Class A)
# Crooked wrought-iron cemetery lantern post emitting pale amber mist light.
# ---------------------------------------------------------------------------
def make_grv_ltn() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    gl = R["glass"]
    ink = R["ink"]

    # Stone curb footing & snowdrift (x=2..12, y=38..45)
    c.chamfer_rect(3, 39, 11, 44, 1, st[2])
    c.hline(4, 10, 39, st[4])
    c.ellipse(7.0, 44.0, 4.5, 1.4, wh[5])
    c.hline(4, 9, 43, wh[6])

    # Slightly crooked forged-iron post rising & bending right into shepherd's crook (y=5..39)
    c.vline(5, 26, 39, kr[2])
    c.vline(6, 26, 39, sl[3])
    c.vline(4, 13, 26, kr[2])
    c.vline(5, 13, 26, sl[4])
    # Crooked top iron scroll arm (x=4..12, y=5..12)
    c.line(5, 12, 7, 6, sl[4])
    c.hline(7, 11, 5, wh[6])  # Rime frost along top of iron crook!
    c.hline(7, 11, 6, sl[4])
    c.line(11, 6, 12, 10, kr[2])
    c.px(8, 8, kr[3])         # Iron scroll curl
    c.vline(7, 7, 9, gl[5])   # Tiny icicle hanging under crook

    # Hanging hexagonal wrought-iron cemetery lantern (x=9..14, y=11..22)
    c.px(11, 10, sl[3])
    c.poly([(10, 12), (12, 12), (14, 14), (10, 14)], kr[2])  # Lantern roof cap
    c.hline(10, 12, 11, wh[5])  # Frost on lantern cap
    # Glowing lantern glass housing
    c.rect(10, 15, 13, 19, og[4])
    c.vline(9, 15, 19, kr[2])
    c.vline(14, 15, 19, kr[1])
    c.hline(10, 13, 20, kr[2])
    c.px(11, 21, kr[2])

    c.outline_silhouette(ink[0])

    # Warm pale-amber mist core inside lantern
    c.rect(11, 16, 12, 18, yl[5])
    c.px(11, 17, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w03-grv-shp", 5, 3, "Class B", make_grv_shp),
    ("sn-w03-grv-mnd", 4, 3, "Class B", make_grv_mnd),
    ("sn-w03-grv-shd", 2, 3, "Class A", make_grv_shd),
    ("sn-w03-grv-stn", 2, 3, "Class A", make_grv_stn),
    ("sn-w03-grv-brz", 2, 2, "Class B", make_grv_brz),
    ("sn-w03-grv-sar", 4, 2, "Class B", make_grv_sar),
    ("sn-w03-grv-crn", 2, 2, "Class B", make_grv_crn),
    ("sn-w03-grv-gat", 4, 4, "Class A", make_grv_gat),
    ("sn-w03-grv-urn", 3, 3, "Class A", make_grv_urn),
    ("sn-w03-grv-ltn", 1, 3, "Class A", make_grv_ltn),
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
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 22, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        f"SN03 Glacier Aurora Runes - Batch {BATCH_NAME} Viking Ship-Stone Graves & Barrows (4x QA | snow-north.json)",
        fill=(230, 240, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(22, 33, 50, 255),
            outline=(58, 78, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (34, 48, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(44, 60, 84, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 88, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 88, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 128, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(30, 44, 64, 255), outline=(96, 128, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(235, 245, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 180, 208, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog(BATCH_NAME, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
