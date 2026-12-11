#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM03 batch gm03_b10.

Slug: gm03_vampire_alchemy_occult / Batch: gm03_b10
Title: 바닥 오망성 마법진·녹은 촛농·찢어진 고서·봉인 룬 데칼 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: Flat 3/4 RPG floor decals ("decal": true on all 10 items)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: float, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 128) -> None:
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


# ---------------------------------------------------------------------------
# 1. gm-w03-dec-pnt (4x4 = 64x64, Class B, decal=True)
# Flat glowing crimson arcane pentagram circle ringed by tiny ivory ritual candles.
# ---------------------------------------------------------------------------
def make_dec_pnt() -> Canvas:
    c = Canvas(4, 4)  # 64x64 flat floor decal
    rd = R["red"]
    mp = R["maple"]
    pk = R["pink"]
    cr = R["cream"]
    og = R["orange"]

    cx, cy = 31.5, 33.0
    rx_o, ry_o = 26.5, 23.0
    rx_i, ry_i = 21.5, 18.6

    # 1) Dark-crimson arcane outer & inner ring aura bands (open transparent interior wedges!)
    for step_r in (-0.8, 0.0, 0.8):
        c.ellipse_ring(cx, cy, rx_o + step_r, ry_o + step_r, mp[0], 180)
        c.ellipse_ring(cx, cy, rx_i + step_r, ry_i + step_r, mp[0], 160)

    # 5 Star Vertices around inner ellipse (starting at top -90 deg)
    pts: list[tuple[int, int]] = []
    candle_pts: list[tuple[int, int]] = []
    for k in range(5):
        ang = math.radians(-90 + k * 72)
        px0 = int(round(cx + rx_i * math.cos(ang)))
        py0 = int(round(cy + ry_i * math.sin(ang)))
        pts.append((px0, py0))
        cpx = int(round(cx + (rx_o + 0.5) * math.cos(ang)))
        cpy = int(round(cy + (ry_o + 0.5) * math.sin(ang)))
        candle_pts.append((cpx, cpy))

    # Pentagram star chords: 0-2-4-1-3-0 (drawn first with dark blood-aura mp[1], then glowing core!)
    order = [(0, 2), (2, 4), (4, 1), (1, 3), (3, 0)]
    for a, b in order:
        c.thick_line(pts[a][0], pts[a][1], pts[b][0], pts[b][1], 1.3, mp[1])

    # Luminous crimson circles & 15 arcane rune ticks between outer and inner rings
    c.ellipse_ring(cx, cy, rx_o, ry_o, rd[3], 180)
    c.ellipse_ring(cx, cy, rx_i, ry_i, rd[4], 160)
    for idx in range(20):
        if idx % 4 == 0:
            continue  # leave space near candles
        ang = math.radians(-90 + idx * 18)
        rx_m = (rx_o + rx_i) * 0.5
        ry_m = (ry_o + ry_i) * 0.5
        gx = int(round(cx + rx_m * math.cos(ang)))
        gy = int(round(cy + ry_m * math.sin(ang)))
        c.px(gx, gy, rd[4])
        c.px(gx + (1 if idx % 2 == 0 else 0), gy + (0 if idx % 2 == 0 else 1), rd[2])

    # Crisp glowing crimson star lines & central blood-sigil ring
    for a, b in order:
        c.line(pts[a][0], pts[a][1], pts[b][0], pts[b][1], rd[4])
    c.ellipse_ring(cx, cy, 6.5, 5.5, rd[3], 48)
    c.ellipse(cx, cy, 2.2, 1.8, rd[4])
    c.px(int(cx), int(cy), pk[5])

    # Hot pink-crimson glowing intersection nodes on the inner pentagon
    for k in range(5):
        ang = math.radians(-90 + 36 + k * 72)
        nx = int(round(cx + 8.2 * math.cos(ang)))
        ny = int(round(cy + 7.1 * math.sin(ang)))
        c.px(nx, ny, pk[5])
        c.px(pts[k][0], pts[k][1], pk[5])

    # 2) Five Tiny Ivory Ritual Candles Ringing the 5 Vertices!
    for cx0, cy0 in candle_pts:
        # Melted crimson/ivory wax puddle under stub
        c.ellipse(float(cx0), float(cy0 + 1), 2.5, 1.5, rd[2])
        # Tiny ivory candle body (2x4px)
        c.rect(cx0 - 1, cy0 - 3, cx0, cy0, cr[5])
        c.vline(cx0 - 1, cy0 - 3, cy0, cr[6])
        c.px(cx0, cy0, mp[0])
        # Pinpoint flickering flame above each candle!
        c.px(cx0 - 1, cy0 - 5, og[4])
        c.px(cx0 - 1, cy0 - 4, og[5])
        c.px(cx0, cy0 - 4, og[3])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w03-dec-run (4x4 = 64x64, Class B, decal=True)
# Flat pale-cyan spectral necromantic summoning circle etched onto dark stone.
# ---------------------------------------------------------------------------
def make_dec_run() -> Canvas:
    c = Canvas(4, 4)  # 64x64 flat floor decal
    ku = R["kuro"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]

    cx, cy = 31.5, 31.5
    rx_o, ry_o = 27.0, 24.0
    rx_i, ry_i = 21.5, 19.0

    # 1) Etched Dark-Stone Circular Rune Channel Band (only along the ring & hexagram grooves!)
    for y in range(4, 60):
        for x in range(2, 62):
            dx = (x - cx) / rx_o
            dy = (y - cy) / ry_o
            r = math.hypot(dx, dy)
            if 0.76 <= r <= 1.02:
                c.px(x, y, ku[1] if r < 0.96 else ku[0])

    # 6 Vertices for Interlocking Necromantic Hexagram (two opposing triangles)
    tri1: list[tuple[int, int]] = []
    tri2: list[tuple[int, int]] = []
    for k in range(3):
        a1 = math.radians(-90 + k * 120)
        a2 = math.radians(90 + k * 120)
        tri1.append((int(round(cx + rx_i * math.cos(a1))), int(round(cy + ry_i * math.sin(a1)))))
        tri2.append((int(round(cx + rx_i * math.cos(a2))), int(round(cy + ry_i * math.sin(a2)))))

    for tri in (tri1, tri2):
        for i in range(3):
            p1, p2 = tri[i], tri[(i + 1) % 3]
            c.thick_line(p1[0], p1[1], p2[0], p2[1], 1.4, ku[1])

    # 2) Spectral Pale-Cyan & Ghostly Teal Glowing Rings
    c.ellipse_ring(cx, cy, rx_o - 0.5, ry_o - 0.5, tl[3], 180)
    c.ellipse_ring(cx, cy, rx_o - 1.2, ry_o - 1.1, gl[5], 180)
    c.ellipse_ring(cx, cy, rx_i, ry_i, gl[5], 160)

    # 12 Carved Spectral Necromantic Runes inside the Dark-Stone Track
    for idx in range(12):
        ang = math.radians(idx * 30 + 15)
        gx = int(round(cx + 24.2 * math.cos(ang)))
        gy = int(round(cy + 21.5 * math.sin(ang)))
        c.px(gx, gy, gl[6])
        c.px(gx - 1, gy, tl[4])
        c.px(gx, gy + 1, gl[4])

    # Glowing Pale-Cyan Hexagram Lines
    for tri in (tri1, tri2):
        for i in range(3):
            p1, p2 = tri[i], tri[(i + 1) % 3]
            c.line(p1[0], p1[1], p2[0], p2[1], gl[5])

    # 4 Cardinal Satellite Sigil Rings (N, S, E, W)
    for sx, sy in ((32, 12), (32, 51), (10, 32), (53, 32)):
        c.ellipse(float(sx), float(sy), 3.4, 3.0, ku[1])
        c.ellipse_ring(float(sx), float(sy), 3.2, 2.8, gl[5], 24)
        c.px(sx, sy, cw[5])

    # Central Spectral Soul-Vortex Medallion
    c.ellipse(cx, cy, 7.0, 6.2, ku[1])
    c.ellipse_ring(cx, cy, 6.8, 6.0, tl[4], 48)
    c.ellipse_ring(cx, cy, 4.0, 3.5, gl[6], 32)
    c.rect(31, 31, 32, 32, cw[5])
    for vx, vy in tri1 + tri2:
        c.px(vx, vy, cw[5])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w03-dec-pag (2x2 = 32x32, Class B, decal=True)
# Flat scatter of yellowed arcane manuscript pages inked with red diagrams.
# ---------------------------------------------------------------------------
def make_dec_pag() -> Canvas:
    c = Canvas(2, 2)  # 32x32 flat floor decal
    dw = R["darkwood"]
    cr = R["cream"]
    ch = R["cha"]
    rd = R["red"]
    ku = R["kuro"]

    # Sheet 1 (Upper-left tilted yellowed grimoire page, x=3..16, y=4..16)
    p1 = [(5, 4), (16, 6), (14, 16), (3, 14)]
    c.poly([(x, y + 1) for x, y in p1], dw[1])  # 1px thin floor contact edge
    c.poly(p1, cr[4])
    c.line(5, 4, 16, 6, ch[6])  # yellowed aged edge
    # Inked crimson arcane circle diagram + dark script lines on Sheet 1
    c.ellipse_ring(9.5, 9.5, 2.5, 2.2, rd[3], 20)
    c.px(9, 9, rd[4])
    c.hline(6, 12, 13, ku[2])

    # Sheet 2 (Main overlapping manuscript page on center-right, x=13..28, y=8..23)
    p2 = [(15, 8), (28, 10), (26, 23), (13, 20)]
    c.poly([(x, y + 1) for x, y in p2], dw[1])
    c.poly(p2, cr[5])
    # Charred/torn bottom-right corner on Sheet 2
    c.px(26, 22, ch[3])
    c.px(25, 23, ch[4])
    c.px(27, 21, ch[2])
    # Red alchemical triangle diagram & Latin ink lines on Sheet 2
    c.poly([(19, 11), (23, 16), (16, 15)], rd[3])
    c.px(19, 14, cr[5])
    c.hline(17, 25, 18, ku[2])
    c.hline(16, 23, 20, ku[2])
    c.px(23, 11, rd[2])
    c.px(24, 11, ku[2])

    # Sheet 3 (Torn scrap at bottom-left, x=5..16, y=19..28)
    p3 = [(6, 19), (15, 18), (16, 26), (11, 28), (5, 26)]
    c.poly([(x, y + 1) for x, y in p3], dw[1])
    c.poly(p3, cr[3])
    c.rect(7, 20, 8, 21, rd[3])  # illuminated red initial letter
    c.hline(10, 14, 21, ku[2])
    c.hline(7, 13, 23, ku[2])
    c.hline(8, 12, 25, ku[2])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w03-dec-wax (2x2 = 32x32, Class B, decal=True)
# Flat spilled pools of crimson and ivory candle wax across flagstones.
# ---------------------------------------------------------------------------
def make_dec_wax() -> Canvas:
    c = Canvas(2, 2)  # 32x32 flat floor decal
    rd = R["red"]
    mp = R["maple"]
    pk = R["pink"]
    cr = R["cream"]
    wh = R["white"]
    ku = R["kuro"]

    # 1) Thick Spilled Crimson Wax Pool (upper-left & center lobes, x=4..20, y=5..21)
    crimson_lobes = [
        (11.5, 12.0, 6.8, 4.8),
        (7.5, 15.0, 3.8, 2.8),
        (16.0, 9.5, 4.2, 2.8),
        (14.0, 17.0, 3.5, 2.4),
    ]
    for lx, ly, rx, ry in crimson_lobes:
        c.ellipse(lx, ly + 0.8, rx + 0.5, ry + 0.5, mp[0])  # thin cooled rim
    for lx, ly, rx, ry in crimson_lobes:
        c.ellipse(lx, ly, rx, ry, rd[2])
    # Raised cooled crimson ridges & glossy specular highlights
    c.ellipse(11.0, 11.5, 4.5, 3.0, rd[3])
    c.ellipse(15.5, 9.2, 2.5, 1.5, rd[3])
    c.hline(9, 12, 10, rd[4])
    c.px(9, 10, pk[5])
    c.px(15, 9, pk[5])
    c.px(7, 14, rd[4])
    # Tiny melted crimson candle stub & burnt black wick embedded in left pool
    c.rect(10, 8, 12, 11, rd[4])
    c.px(10, 8, pk[5])
    c.px(11, 7, ku[1])

    # 2) Overlapping Solidified Ivory-White Wax Pool (lower-right, x=15..28, y=15..27)
    ivory_lobes = [
        (21.0, 20.5, 6.0, 4.2),
        (25.0, 23.0, 3.4, 2.3),
        (17.5, 23.5, 3.2, 2.2),
    ]
    for lx, ly, rx, ry in ivory_lobes:
        c.ellipse(lx, ly + 0.8, rx + 0.5, ry + 0.5, cr[1])
    for lx, ly, rx, ry in ivory_lobes:
        c.ellipse(lx, ly, rx, ry, cr[4])
    c.ellipse(20.5, 20.0, 4.0, 2.6, cr[5])
    c.hline(19, 22, 19, wh[6])
    c.px(24, 22, wh[6])

    # Scattered tiny wax droplets across flagstones
    for dx, dy, dcol in ((5, 9, rd[3]), (9, 22, rd[2]), (25, 13, cr[5]), (13, 26, cr[4])):
        c.rect(dx, dy, dx + 1, dy + 1, dcol)
    return c


# ---------------------------------------------------------------------------
# 5. gm-w03-dec-ash (3x2 = 48x32, Class B, decal=True)
# Flat circular white salt-and-ash protective ring broken at one edge.
# ---------------------------------------------------------------------------
def make_dec_ash() -> Canvas:
    c = Canvas(3, 2)  # 48x32 flat floor decal
    wh = R["white"]
    cw = R["coolwhite"]
    sn = R["stone"]
    ku = R["kuro"]
    rd = R["red"]

    cx, cy = 23.5, 15.5
    rx, ry = 19.0, 11.2

    # Poured White Salt & Grey Ash Protective Ward Ring — BROKEN at front-right (28..68 deg)!
    for deg in range(0, 360, 2):
        if 28 <= deg <= 68:
            continue  # deliberate broken breach in protective salt circle!
        rad = math.radians(deg)
        for dr in (-1.2, -0.4, 0.4, 1.2):
            px0 = int(round(cx + (rx + dr) * math.cos(rad)))
            py0 = int(round(cy + (ry + dr * 0.7) * math.sin(rad)))
            if abs(dr) > 0.9:
                col = sn[3] if (deg % 6 == 0) else cw[2]
            elif (deg // 4) % 5 == 0:
                col = sn[2]  # dark ritual ash fleck mixed in salt
            else:
                col = wh[6] if dr <= 0 else wh[4]
            c.px(px0, py0, col)

        # Fine scattered loose salt grains hugging the ring
        if deg % 14 == 0:
            gx = int(round(cx + (rx + (2.4 if deg % 28 == 0 else -2.4)) * math.cos(rad)))
            gy = int(round(cy + (ry + (1.6 if deg % 28 == 0 else -1.6)) * math.sin(rad)))
            c.px(gx, gy, cw[4])

    # Scuffed & smeared outward-dragged ash/salt trails across the broken breach (x=29..41, y=21..29)
    c.line(29, 23, 35, 27, sn[2])
    c.line(31, 22, 38, 26, cw[3])
    c.line(34, 21, 41, 24, sn[3])
    for sx, sy, scol in (
        (33, 25, wh[5]), (36, 27, wh[4]), (39, 25, cw[4]), (32, 27, ku[2]), (37, 23, wh[5]),
    ):
        c.px(sx, sy, scol)

    # Small scorched ritual ash remnant & dead ember smudge in center of ring
    c.ellipse(23.5, 15.5, 4.2, 2.4, ku[2])
    c.ellipse(23.0, 15.5, 2.5, 1.4, sn[3])
    c.px(24, 15, rd[2])  # single dying red ember fleck in ash
    c.px(22, 16, cw[3])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w03-dec-gls (2x2 = 32x32, Class B, decal=True)
# Shattered laboratory glass shards pooled in glowing emerald alchemical spill.
# ---------------------------------------------------------------------------
def make_dec_gls() -> Canvas:
    c = Canvas(2, 2)  # 32x32 flat floor decal
    gr = R["green"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    ch = R["cha"]

    # 1) Glowing Emerald Alchemical Liquid Spill Pool (x=5..27, y=8..26)
    pool_lobes = [
        (16.0, 17.5, 8.5, 5.8),
        (10.0, 20.5, 4.8, 3.2),
        (22.5, 15.0, 4.5, 3.0),
        (21.0, 22.0, 4.2, 2.6),
    ]
    for lx, ly, rx, ry in pool_lobes:
        c.ellipse(lx, ly, rx + 0.6, ry + 0.6, gr[1])
    for lx, ly, rx, ry in pool_lobes:
        c.ellipse(lx, ly, rx, ry, gr[3])
    # Luminous glowing emerald core swirls
    c.ellipse(16.0, 17.2, 5.5, 3.5, gr[4])
    c.ellipse(15.5, 17.0, 3.0, 1.8, gr[5])
    c.ellipse(22.0, 15.0, 2.2, 1.3, gr[4])
    # Small splash droplets outside main puddle
    c.rect(5, 13, 6, 14, gr[3])
    c.px(5, 13, gr[5])
    c.rect(26, 21, 27, 22, gr[3])
    c.px(26, 21, gr[4])

    # 2) Broken Flask Neck with Brass/Cork Collar lying on upper-left (x=6..13, y=6..13)
    c.poly([(6, 8), (9, 6), (11, 8), (8, 10)], ch[5])  # corked brass mouth
    c.px(8, 7, ch[7])
    # Jagged broken curved glass flask shoulder attached to neck
    c.poly([(8, 10), (11, 8), (14, 11), (12, 14), (9, 13)], gl[4])
    c.line(9, 10, 13, 11, gl[6])
    c.px(10, 9, wh[6])

    # 3) Crisp Triangular Shattered Glass Shards Scattered In & Around Spill!
    shards = [
        [(15, 13), (19, 14), (17, 16)],
        [(11, 18), (14, 19), (12, 22)],
        [(20, 18), (24, 19), (22, 21)],
        [(16, 23), (19, 25), (15, 26)],
        [(24, 11), (27, 12), (25, 14)],
    ]
    for s_pts in shards:
        c.poly(s_pts, gl[5])
        c.px(s_pts[0][0], s_pts[0][1], wh[6])
        c.px(s_pts[1][0], s_pts[1][1], tl[5])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w03-dec-sig (3x3 = 48x48, Class B, decal=True)
# Flat carved dark-slate floor medallion inlaid with crimson-and-gold bat crest.
# ---------------------------------------------------------------------------
def make_dec_sig() -> Canvas:
    c = Canvas(3, 3)  # 48x48 flat flush floor medallion decal
    ku = R["kuro"]
    sn = R["stone"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    pk = R["pink"]

    cx, cy = 23.5, 23.5
    rx_o, ry_o = 20.5, 18.5

    # Flush Dark-Slate & Gold Floor Medallion Disc
    for y in range(3, 45):
        for x in range(2, 46):
            dx = (x - cx) / rx_o
            dy = (y - cy) / ry_o
            r = math.hypot(dx, dy)
            if r <= 1.0:
                if r > 0.93:
                    col = ku[0]  # flush stone seam groove
                elif 0.80 < r <= 0.93:
                    col = sn[1] if ((x + y) % 7 != 0) else sn[2]  # carved slate border stones
                elif 0.73 < r <= 0.80:
                    col = ch[5]  # outer inlaid brass ring
                elif 0.22 < r <= 0.73:
                    col = ku[1] if (x + y) % 4 != 0 else mp[0]   # deep obsidian-burgundy field
                else:
                    col = mp[1]
                c.px(x, y, col)

    # Radial masonry joints on outer slate ring + 4 cardinal gold rivets
    c.vline(23, 5, 8, ku[0])
    c.vline(23, 39, 42, ku[0])
    c.hline(4, 7, 23, ku[0])
    c.hline(40, 43, 23, ku[0])
    for gx, gy in ((23, 9), (23, 38), (8, 23), (39, 23)):
        c.rect(gx, gy, gx + 1, gy + 1, ch[7])

    # Inlaid Spread-Wing Crimson & Gold Vampire Bat Family Crest! (x=9..38, y=15..31)
    # Left & Right spread bat wings (golden brass inlay outline + crimson enamel fill)
    left_wing = [(22, 21), (17, 16), (10, 18), (12, 23), (15, 27), (19, 25), (22, 27)]
    right_wing = [(25, 21), (30, 16), (37, 18), (35, 23), (32, 27), (28, 25), (25, 27)]
    c.poly(left_wing, ch[6])
    c.poly(right_wing, ch[6])
    c.poly([(21, 22), (17, 18), (12, 19), (14, 24), (19, 24)], rd[2])
    c.poly([(26, 22), (30, 18), (35, 19), (33, 24), (28, 24)], rd[2])

    # Center Bat Head, Pointed Ears, Tail Spire & Glowing Ruby Heart Gem
    c.rect(22, 18, 25, 29, ch[6])
    c.px(22, 16, ch[7])  # left bat ear
    c.px(22, 17, ch[6])
    c.px(25, 16, ch[7])  # right bat ear
    c.px(25, 17, ch[6])
    c.vline(23, 29, 32, ch[5])  # pointed heraldic tail
    c.vline(24, 29, 31, ch[5])

    # Central Ruby Jewel Inlay
    c.rect(22, 22, 25, 25, rd[3])
    c.rect(23, 23, 24, 24, rd[5])
    c.px(23, 23, pk[5])
    c.px(17, 17, og[5])
    c.px(30, 17, og[5])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w03-dec-cog (2x2 = 32x32, Class B, decal=True)
# Flat scatter of antique brass gears, tiny springs, and broken watch glass.
# ---------------------------------------------------------------------------
def make_dec_cog() -> Canvas:
    c = Canvas(2, 2)  # 32x32 flat floor decal
    dw = R["darkwood"]
    ch = R["cha"]
    og = R["orange"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]

    # 1) Large Spoked Antique Brass Cogwheel lying flat on upper-left (cx=11.5, cy=12.5)
    c.ellipse_ring(11.5, 13.5, 6.2, 4.8, dw[0], 36)  # 1px floor contact shadow
    c.ellipse_ring(11.5, 12.5, 6.2, 4.8, ch[5], 20)  # gear teeth
    c.ellipse_ring(11.5, 12.5, 5.2, 4.0, ch[6], 40)
    # 4 Brass spokes + central axle hub
    c.hline(7, 16, 12, ch[5])
    c.vline(11, 9, 16, ch[5])
    c.ellipse(11.5, 12.5, 2.0, 1.6, ch[7])
    c.px(11, 12, dw[0])
    c.px(8, 10, og[5])

    # 2) Medium Meshing Steel Gear on center-right (cx=21.5, cy=17.5)
    c.ellipse_ring(21.5, 18.5, 4.4, 3.4, dw[0], 28)
    c.ellipse(21.5, 17.5, 4.2, 3.2, st[3])
    c.ellipse_ring(21.5, 17.5, 4.4, 3.4, st[5], 14)
    c.ellipse(21.5, 17.5, 1.5, 1.2, dw[0])
    c.px(19, 16, wh[6])

    # 3) Tiny Golden Escape Wheel at top-right (cx=24, cy=9)
    c.ellipse(24.0, 9.0, 2.4, 1.8, ch[6])
    c.px(24, 9, dw[0])
    c.px(23, 8, og[5])

    # 4) Coiled Copper/Brass Spiral Hairspring at bottom-left (x=5..12, y=20..26)
    c.ellipse_ring(8.5, 23.0, 3.2, 2.4, ch[5], 24)
    c.ellipse_ring(8.5, 23.0, 1.6, 1.2, ch[7], 14)
    c.line(11, 24, 14, 25, ch[6])  # sprung tail end

    # 5) Cracked Pocket-Watch Crystal Glass Shard at bottom-right (x=16..26, y=22..27)
    c.poly([(16, 24), (22, 22), (26, 25), (20, 27)], gl[4])
    c.line(17, 24, 22, 23, gl[6])
    c.px(19, 23, wh[6])
    c.px(21, 23, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w03-dec-key (2x2 = 32x32, Class B, decal=True)
# Single crimson-wax-sealed gothic letter lying beside an antique iron key.
# ---------------------------------------------------------------------------
def make_dec_key() -> Canvas:
    c = Canvas(2, 2)  # 32x32 flat floor decal
    dw = R["darkwood"]
    cr = R["cream"]
    wh = R["white"]
    rd = R["red"]
    pk = R["pink"]
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]

    # 1) Tilted Parchment Gothic Letter Envelope (x=4..20, y=6..19)
    env = [(6, 6), (20, 9), (18, 19), (4, 16)]
    c.poly([(x, y + 1) for x, y in env], dw[1])  # 1px contact edge on floor
    c.poly(env, cr[5])
    c.line(6, 6, 20, 9, wh[6])  # crisp top-left parchment highlight
    # Triangular envelope flap fold seams converging at center (12, 13)
    c.line(6, 6, 12, 13, cr[3])
    c.line(20, 9, 12, 13, cr[3])
    c.line(4, 16, 10, 13, cr[4])
    c.line(18, 19, 14, 14, cr[4])

    # Plump Embossed Crimson Wax Seal + Tiny Ribbon Tails in center of envelope!
    c.line(11, 14, 10, 17, rd[2])
    c.line(13, 14, 14, 17, rd[2])
    c.ellipse(12.0, 13.0, 2.4, 2.0, rd[2])
    c.ellipse(11.8, 12.8, 1.6, 1.4, rd[4])
    c.px(11, 12, pk[5])

    # 2) Ornate Antique Forged-Iron Skeleton Key Lying Diagonally Below-Right (x=14..28, y=15..27)
    # 1px contact shadow under key
    c.line(25, 19, 15, 27, dw[0])
    # Ornate trefoil bow ring of key at upper-right (cx=25, cy=17.5)
    c.ellipse_ring(25.0, 17.5, 2.8, 2.4, ku[3], 24)
    c.ellipse_ring(25.0, 17.2, 2.5, 2.1, st[5], 24)
    c.px(23, 16, wh[6])
    c.px(26, 19, ch[4])  # subtle antique rust patina

    # Long iron key stem running down-left from (23, 19) to (14, 25)
    c.line(23, 19, 14, 25, st[5])
    c.line(23, 20, 15, 25, ku[3])
    c.px(20, 21, ch[4])

    # Notched skeleton-key bit ward teeth projecting down-right from tip (x=15..18, y=25..28)
    c.rect(15, 25, 18, 27, st[4])
    c.px(16, 27, dw[0])  # notched ward cutout!
    c.px(15, 25, wh[6])
    c.px(18, 26, st[5])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w03-dec-shd (3x2 = 48x32, Class B, decal=True)
# Jagged dark-stone floor fissure venting faint eerie cyan-violet mist.
# ---------------------------------------------------------------------------
def make_dec_shd() -> Canvas:
    c = Canvas(3, 2)  # 48x32 flat floor decal
    sn = R["stone"]
    ku = R["kuro"]
    nv = R["navy"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # Main jagged fissure backbone points across 48x32 stone floor
    spine = [(5, 17), (11, 15), (17, 18), (24, 14), (31, 17), (37, 14), (43, 16)]

    # 1) Bevelled Shattered Stone Fissure Lips & Secondary Hairline Cracks
    for i in range(len(spine) - 1):
        x1, y1 = spine[i]
        x2, y2 = spine[i + 1]
        c.thick_line(x1, y1, x2, y2, 3.0, sn[1])
        c.thick_line(x1, y1 + 1, x2, y2 + 1, 2.0, sn[3])  # lower crack lip catches top-left light!

    # Branching hairline stone fractures
    branches = [
        ((11, 15), (7, 9)),
        ((17, 18), (14, 25)),
        ((24, 14), (21, 8)),
        ((31, 17), (34, 25)),
        ((37, 14), (41, 8)),
    ]
    for (bx1, by1), (bx2, by2) in branches:
        c.line(bx1, by1, bx2, by2, ku[1])
        c.line(bx1 + 1, by1, bx2 + 1, by2, sn[2])

    # 2) Deep Void Chasm Core along Spine
    for i in range(len(spine) - 1):
        x1, y1 = spine[i]
        x2, y2 = spine[i + 1]
        c.thick_line(x1, y1, x2, y2, 1.5, R["ink"][0])

    # 3) Eerie Spectral Cyan-Violet Mist Venting Upward from 3 Chasm Pockets!
    # Violet-indigo outer spectral aura pockets (navy[2..4])
    vents = [(13, 16), (24, 14), (35, 15)]
    for vx, vy in vents:
        c.ellipse(float(vx), float(vy - 2), 3.6, 2.8, nv[2])
        c.ellipse(float(vx), float(vy - 3), 2.5, 2.2, nv[4])
        # Curling pale-cyan spirit tendril rising from fissure!
        c.vline(vx, vy - 6, vy, tl[4])
        c.vline(vx + 1, vy - 5, vy - 1, gl[5])
        c.px(vx - 1, vy - 7, nv[5])
        c.px(vx, vy - 7, gl[6])
        c.px(vx, vy - 3, cw[5])

    # Subtle glowing cyan energy seam deep along the fissure floor
    c.line(11, 15, 17, 18, tl[3])
    c.line(24, 14, 31, 17, gl[4])
    c.px(20, 16, gl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w03-dec-pnt", 4, 4, "Class B (decal)", make_dec_pnt),
    ("gm-w03-dec-run", 4, 4, "Class B (decal)", make_dec_run),
    ("gm-w03-dec-pag", 2, 2, "Class B (decal)", make_dec_pag),
    ("gm-w03-dec-wax", 2, 2, "Class B (decal)", make_dec_wax),
    ("gm-w03-dec-ash", 3, 2, "Class B (decal)", make_dec_ash),
    ("gm-w03-dec-gls", 2, 2, "Class B (decal)", make_dec_gls),
    ("gm-w03-dec-sig", 3, 3, "Class B (decal)", make_dec_sig),
    ("gm-w03-dec-cog", 2, 2, "Class B (decal)", make_dec_cog),
    ("gm-w03-dec-key", 2, 2, "Class B (decal)", make_dec_key),
    ("gm-w03-dec-shd", 3, 2, "Class B (decal)", make_dec_shd),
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
    cell_w, cell_h = 328, 372
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM03 Gothic Manor - Batch gm03_b10 Arcane Pentagrams, Ritual Wax & Floor Decals (4x QA | gothic-manor.json)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 30, 44, 255),
            outline=(62, 74, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 42, 58, 255), outline=(102, 116, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(230, 236, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 174, 198, 255))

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

    verify_against_catalog("gm03_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
