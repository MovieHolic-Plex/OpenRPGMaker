#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM03 batch gm03_b09.

Slug: gm03_vampire_alchemy_occult / Batch: gm03_b09
Title: 비밀 통로 회전 책장·숨겨진 레버·비밀 금고·봉인 문 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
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
# 1. gm-w03-sec-shf (3x4 = 48x64, Class A)
# Carved mahogany gothic bookcase pivoted slightly ajar revealing a shadowed secret corridor.
# ---------------------------------------------------------------------------
def make_sec_shf() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    sn = R["stone"]
    ch = R["cha"]
    rd = R["red"]
    nv = R["navy"]
    gr = R["green"]
    og = R["orange"]

    # 1) Outer Carved Mahogany Wall-Casing Frame (x=4..43, y=4..59)
    # True 3/4 rectangular top cornice plane (y=4..10 -> 7px deep parallel top!)
    c.rect(4, 4, 43, 10, wd[3])
    c.hline(4, 43, 4, wd[4])
    c.hline(4, 43, 10, fw[3])
    # Outer vertical casing pillars & stone threshold base
    c.rect(5, 11, 8, 59, dw[2])
    c.vline(5, 11, 59, wd[3])
    c.rect(39, 11, 42, 58, dw[1])
    c.vline(39, 11, 58, wd[2])
    c.rect(5, 55, 42, 58, sn[2])
    c.hline(5, 42, 55, sn[3])

    # 2) Shadowed Secret Stone Corridor Revealed on Right Side (x=29..38, y=11..56)
    c.rect(29, 11, 38, 55, R["ink"][0])
    # Distant stone arch & descending stone steps inside secret passage!
    c.hline(31, 38, 17, sn[0])
    c.vline(37, 17, 45, sn[0])
    for sy, sc in ((46, sn[0]), (49, sn[1]), (52, sn[2])):
        c.rect(30, sy, 38, sy + 2, sc)
    # Warm hidden torchlight reflection deep inside corridor wall (x=34..37, y=26..34)
    c.rect(35, 27, 37, 33, og[1])
    c.vline(36, 28, 32, og[3])
    # Curved brass caster scrape arc on stone threshold (x=28..38, y=56..57)
    c.hline(28, 37, 56, ch[4])
    c.px(35, 57, ch[5])

    # 3) Pivoted Mahogany Bookcase Swung Slightly Forward-Left Ajar! (x=6..30, y=12..60)
    # Angled 3/4 top edge of swung bookcase protruding slightly forward on right (x=7..30, y=12..15)
    c.poly([(7, 11), (28, 12), (30, 15), (7, 13)], wd[4])
    # Thick right side thickness of pivoted bookcase (x=28..30, y=15..60) showing brass latch bolt!
    c.rect(28, 15, 30, 60, wd[2])
    c.vline(28, 15, 60, fw[3])
    c.rect(29, 34, 30, 37, ch[6])  # secret brass spring latch bolt!

    # Main front face of pivoted bookcase (x=7..28, y=14..60)
    c.rect(7, 14, 28, 60, dw[2])
    c.frame(7, 14, 28, 59, wd[3])
    # Four shelf cavities packed with gothic tomes (shelves at y=24, 35, 46, 56)
    book_pal = [rd[2], nv[3], ch[4], gr[2], rd[1], ch[6], nv[2], fw[3]]
    for s_idx, sy0 in enumerate((16, 26, 37, 48)):
        c.rect(9, sy0, 26, sy0 + 7, dw[0])
        c.hline(8, 27, sy0 + 8, wd[3])
        bx = 10
        b_i = s_idx * 2
        while bx <= 24:
            bw = 2 if (bx % 3 != 0) else 3
            bh = 6 if (bx + s_idx) % 2 == 0 else 5
            bcol = book_pal[b_i % len(book_pal)]
            # Special tilted secret trigger book on 2nd shelf!
            if s_idx == 1 and bx >= 21:
                c.line(22, sy0 + 2, 25, sy0 + 7, rd[3])
                c.line(23, sy0 + 2, 26, sy0 + 7, ch[6])
                break
            c.rect(bx, sy0 + (7 - bh), min(25, bx + bw - 1), sy0 + 7, bcol)
            c.hline(bx, min(25, bx + bw - 1), sy0 + (7 - bh) + 1, ch[6])
            bx += bw
            b_i += 1

    c.outline_silhouette(dw[0], 2, 2, 45, 61)
    # Re-pop faint hidden corridor torch glow AFTER outline
    c.px(36, 29, og[4])
    c.px(36, 30, og[3])

    c.shadow_under(6, 43, 60, 62, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w03-sec-saf (3x3 = 48x48, Class A)
# Heavy dark-iron Victorian vault safe with ornate gold pinstriping and brass dial wheel.
# ---------------------------------------------------------------------------
def make_sec_saf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    og = R["orange"]

    # Heavy cast-iron flanged wheel/block feet at base (y=40..44)
    for fx in (8, 35):
        c.rect(fx, 40, fx + 4, 44, ku[2])
        c.vline(fx, 40, 44, st[4])
        c.hline(fx, fx + 4, 43, ch[4])

    # True 3/4 Rectangular Cast-Iron Top Slab (x=6..41, y=5..13 -> 9px deep parallel top!)
    c.rect(6, 5, 41, 13, ku[3])
    c.hline(6, 41, 5, ku[4])
    c.frame(8, 7, 39, 11, ch[4])  # subtle gold pinstripe on top slab
    c.hline(6, 41, 13, st[5])     # crisp front iron bevel!

    # Heavy Riveted Front Vault Body (x=6..41, y=14..40)
    c.rect(6, 14, 41, 40, ku[1])
    c.hline(6, 41, 14, ku[0])  # 1px top overhang shadow
    c.vline(6, 14, 40, ku[4])
    c.vline(7, 14, 40, ku[3])
    c.vline(40, 14, 40, ku[2])

    # Recessed Heavy Vault Door (x=10..37, y=16..38)
    c.rect(10, 16, 37, 38, ku[2])
    c.frame(10, 16, 37, 38, ku[0])

    # Ornate Victorian Gold-Leaf Pinstriping & Corner Filigree on Door (x=12..35, y=18..36)
    c.frame(12, 18, 35, 36, ch[5])
    for cx0, cy0 in ((13, 19), (33, 19), (13, 34), (33, 34)):
        c.px(cx0, cy0, ch[7])
        c.px(cx0 + 1, cy0, ch[6])

    # Antique Brass Manufacturer Plaque near top center (x=19..28, y=20..21)
    c.rect(19, 20, 28, 21, ch[5])
    c.hline(20, 27, 20, ch[7])

    # Heavy Barrel Hinges mounted on right edge of door (x=37..39, y=18..22 & y=32..36)
    for hy in (18, 32):
        c.rect(37, hy, 39, hy + 4, ku[4])
        c.hline(37, 39, hy, ch[6])
        c.hline(37, 39, hy + 4, ch[5])
        c.vline(37, hy + 1, hy + 3, st[5])

    # Central Gleaming Brass Combination Dial Wheel (cx=24.5, cy=28.0, r=4.0)
    c.ellipse(24.5, 28.0, 4.0, 4.0, ku[0])
    c.ellipse(24.5, 28.0, 3.4, 3.4, st[4])
    c.ellipse_ring(24.5, 28.0, 3.2, 3.2, ch[6], 24)
    c.ellipse(24.5, 28.0, 1.5, 1.5, ch[7])
    c.px(24, 28, og[5])

    # Steel-and-Brass T-Handle Drop Lever to left of dial (x=15..18, y=26..32)
    c.rect(16, 26, 17, 28, ch[6])
    c.hline(14, 19, 27, st[6])
    c.vline(16, 28, 32, st[5])
    c.px(16, 32, ch[7])

    # Perimeter steel rivets around outer vault frame
    for rx in (8, 16, 24, 32, 39):
        c.px(rx, 15, st[5])
        c.px(rx, 39, st[4])

    c.outline_silhouette(ku[0], 4, 3, 43, 45)
    c.shadow_under(7, 42, 45, 46, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w03-sec-lvr (2x3 = 32x48, Class A)
# Carved stone wall bracket candlestick angled downward as a hidden mechanism lever.
# ---------------------------------------------------------------------------
def make_sec_lvr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    sn = R["stone"]
    ku = R["kuro"]
    ch = R["cha"]
    og = R["orange"]
    cr = R["cream"]

    # 1) Carved Gothic Stone Pilaster Pedestal Column (x=5..21, y=5..44)
    # 3/4 Square Stone Capital Top Plane (y=5..10 -> 6px deep parallel top!)
    c.rect(5, 5, 21, 10, sn[4])
    c.hline(5, 21, 5, sn[5])
    c.hline(5, 21, 10, sn[6])
    # Moulded stone neck & shaft (y=11..39)
    c.rect(6, 11, 20, 13, sn[2])
    c.rect(7, 14, 19, 39, sn[3])
    c.vline(7, 14, 39, sn[4])
    c.vline(19, 14, 39, sn[1])
    # Carved stone gargoyle/lion relief brow above mechanism slot (y=14..18)
    c.rect(10, 15, 16, 18, sn[4])
    c.px(11, 16, ku[1])
    c.px(15, 16, ku[1])
    # Stepped 3/4 stone plinth foot (y=39..44)
    c.rect(5, 39, 21, 41, sn[4])
    c.hline(5, 21, 41, sn[5])
    c.rect(5, 42, 21, 44, sn[2])

    # 2) Exposed Hidden Iron-and-Brass Gear Slot in Pilaster Face (x=11..16, y=20..31)
    c.rect(11, 20, 16, 31, ku[0])
    # Visible internal brass ratchet teeth inside vertical slot!
    for gy in (21, 23, 25, 27, 29):
        c.px(12, gy, ch[5])
        c.px(13, gy + 1, ch[6])
    # Brass escutcheon collar around pivot at (14, 24)
    c.rect(12, 23, 16, 26, ch[5])
    c.px(13, 24, ch[7])

    # 3) Disguised Brass Candlestick Arm Pulled Sharply Downward at 45° as Lever! (x=15..27, y=24..34)
    c.line(15, 24, 24, 31, ch[6])
    c.line(15, 25, 24, 32, ch[4])
    c.px(18, 26, og[5])
    # Tilted brass candle drip-cup & angled unlit ivory wax candle pointing down-right!
    c.line(23, 29, 25, 33, ch[7])
    c.line(24, 30, 28, 27, cr[5])
    c.line(25, 31, 29, 28, cr[3])
    c.px(29, 27, ku[2])  # snuffed charred wick tip

    c.outline_silhouette(sn[0], 3, 3, 30, 45)
    c.shadow_under(6, 23, 45, 46, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w03-sec-dor (3x4 = 48x64, Class A)
# Ornate black-iron secret vault door set with three glowing crimson ruby seal sockets.
# ---------------------------------------------------------------------------
def make_sec_dor() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    sn = R["stone"]
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    rd = R["red"]
    pk = R["pink"]

    # 1) Massive Carved Gothic Stone Portal Frame (x=4..43, y=3..60)
    # True 3/4 Rectangular Stone Lintel Cornice Top Plane (y=3..9 -> 7px deep parallel top!)
    c.rect(4, 3, 43, 9, sn[3])
    c.hline(4, 43, 3, sn[4])
    c.hline(4, 43, 9, sn[5])
    c.hline(4, 43, 10, sn[1])  # overhang shadow

    # Heavy carved stone side jamb columns (x=5..10 and x=37..42, y=11..56)
    for jx in (5, 37):
        c.rect(jx, 11, jx + 5, 56, sn[2])
        c.vline(jx, 11, 56, sn[4])
        c.vline(jx + 5, 11, 56, sn[1])
        for my in (20, 32, 44):
            c.hline(jx, jx + 5, my, sn[0])
    # Stone frieze header above iron vault door (x=11..36, y=11..15)
    c.rect(11, 11, 36, 15, sn[2])
    c.hline(11, 36, 15, sn[0])

    # 3/4 Stone Threshold Step at Bottom (x=4..43, y=56..60)
    c.rect(4, 56, 43, 58, sn[3])
    c.hline(4, 43, 58, sn[4])
    c.rect(4, 59, 43, 60, sn[1])

    # 2) Recessed Ornate Forged Black-Iron Seal Door (x=11..36, y=16..55)
    c.rect(11, 16, 36, 55, ku[1])
    c.frame(12, 17, 35, 54, ku[3])
    # Center vertical vault locking bar & wrought-iron gothic ribs
    c.rect(23, 17, 24, 54, ku[2])
    c.hline(12, 35, 37, ku[3])
    c.hline(12, 35, 47, ku[3])
    for rx in (14, 33):
        for ry in (19, 28, 39, 51):
            c.px(rx, ry, st[5])

    # Arcane Triangle Seal Plate & Channels on Upper-Center of Iron Door
    sockets = [(23, 23), (17, 33), (30, 33)]
    # Connecting arcane triangle channels etched in iron & crimson
    c.line(23, 23, 17, 33, rd[1])
    c.line(23, 23, 30, 33, rd[1])
    c.hline(17, 30, 33, rd[1])
    c.ellipse_ring(23.5, 29.5, 9.0, 9.0, ch[4], 48)

    # Gold-bezelled seal sockets
    for sx, sy in sockets:
        c.ellipse(float(sx), float(sy), 3.0, 3.0, ch[5])
        c.ellipse(float(sx), float(sy), 2.0, 2.0, rd[3])

    c.outline_silhouette(ku[0], 2, 1, 45, 61)

    # Re-pop Three Glowing Crimson Ruby Seal Sockets & Pulse Channels AFTER outline!
    c.line(23, 25, 18, 32, rd[2])
    c.line(24, 25, 29, 32, rd[2])
    c.hline(19, 28, 33, rd[2])
    for sx, sy in sockets:
        c.rect(sx - 1, sy - 1, sx + 1, sy + 1, rd[3])
        c.px(sx, sy - 1, rd[5])
        c.px(sx - 1, sy, rd[4])
        c.px(sx, sy, pk[5])

    c.shadow_under(5, 44, 61, 62, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w03-sec-trp (2x2 = 32x32, Class B, decal=True)
# Heavy iron-bound wooden cellar trapdoor set flush into stone flags with pull ring.
# ---------------------------------------------------------------------------
def make_sec_trp() -> Canvas:
    c = Canvas(2, 2)  # 32x32, flush floor decal (decal=True, NO vertical box, NO external shadow)
    fg = R["flagstone"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ku = R["kuro"]
    st = R["steel"]

    # Flush bevelled stone flagstone curb rim framing trapdoor (x=3..28, y=4..27)
    c.chamfer_rect(3, 4, 28, 27, 1, fg[2])
    c.hline(4, 27, 4, fg[3])
    c.vline(3, 5, 26, fg[3])
    # Stone mortar joints around curb
    for mx in (11, 20):
        c.vline(mx, 4, 6, fg[0])
        c.vline(mx, 25, 27, fg[0])
    c.hline(3, 5, 15, fg[0])
    c.hline(26, 28, 15, fg[0])

    # Recessed 1px flush pocket groove + heavy dark-oak plank hatch (x=6..25, y=7..24)
    c.rect(6, 7, 25, 24, dw[0])
    c.rect(7, 8, 24, 24, wd[2])
    # Vertical oak planks with subtle top-left highlight & dark plank seams
    for px0 in (7, 11, 16, 20):
        c.vline(px0, 8, 24, wd[3])
    for sx in (10, 15, 19):
        c.vline(sx, 8, 24, dw[1])
    c.hline(7, 24, 24, fw[2])

    # Heavy riveted black-iron perimeter binding frame & top hinge straps
    c.frame(7, 8, 24, 24, ku[2])
    for hx in (9, 21):
        c.rect(hx, 5, hx + 1, 13, ku[3])
        c.px(hx, 6, st[5])
        c.px(hx, 10, st[5])
        c.px(hx, 12, st[4])

    # Corner iron rivets
    for rx, ry in ((8, 9), (23, 9), (8, 23), (23, 23)):
        c.px(rx, ry, st[5])

    # Forged Steel Pull-Ring & Staple Plate near front edge (cx=15.5, cy=19.5)
    c.rect(14, 16, 17, 18, ku[3])
    c.px(15, 16, st[5])
    # 1px contact shadow of iron ring resting flat on planks
    c.ellipse_ring(15.5, 20.5, 3.0, 2.0, dw[0], 24)
    c.ellipse_ring(15.5, 19.8, 3.0, 2.0, st[5], 24)
    c.px(14, 18, st[6])
    c.px(15, 18, st[6])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w03-sec-ped (2x2 = 32x32, Class B)
# Carved gothic stone mechanism plinth with glowing crimson keyhole recess.
# ---------------------------------------------------------------------------
def make_sec_ped() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    sn = R["stone"]
    ku = R["kuro"]
    ch = R["cha"]
    rd = R["red"]
    pk = R["pink"]

    # Stepped 3/4 stone base (x=5..26, y=23..28)
    c.rect(5, 23, 26, 25, sn[3])
    c.hline(5, 26, 23, sn[4])
    c.rect(5, 26, 26, 28, sn[1])

    # Carved gothic stone mechanism column body (x=7..24, y=13..23)
    c.rect(7, 13, 24, 23, sn[2])
    c.vline(7, 13, 23, sn[4])
    c.vline(24, 13, 23, sn[0])
    # Mechanical sliding seam line around waist of plinth
    c.hline(7, 24, 21, ku[1])

    # True 3/4 Square Stone Mechanism Top Cap (x=6..25, y=5..12 -> 8px deep parallel top!)
    c.rect(6, 5, 25, 12, sn[3])
    c.hline(6, 25, 5, sn[4])
    c.frame(8, 7, 23, 10, sn[2])
    c.rect(13, 8, 18, 9, ch[5])  # inlaid brass mechanism plate on top!
    c.hline(6, 25, 12, sn[5])    # crisp front lip

    # Front Ornate Dark-Iron & Brass Keyhole Socket Escutcheon (x=11..20, y=14..22)
    c.chamfer_rect(11, 14, 20, 22, 1, ku[2])
    c.frame(12, 15, 19, 21, ch[5])

    c.outline_silhouette(ku[0], 3, 3, 28, 29)
    # Re-pop Glowing Crimson Gem-Keyhole Recess AFTER outline!
    c.rect(14, 16, 17, 18, rd[3])
    c.rect(15, 18, 16, 20, rd[4])
    c.px(15, 17, pk[5])
    c.px(16, 17, rd[5])
    c.px(15, 9, rd[4])  # tiny crimson jewel seam on top plate

    c.shadow_under(6, 27, 29, 30, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w03-sec-sw1 (2x2 = 32x32, Class B, hang=True)
# Recessed stone wall niche revealing oiled brass secret-door trigger lever.
# ---------------------------------------------------------------------------
def make_sec_sw1() -> Canvas:
    c = Canvas(2, 2)  # 32x32, wall-mounted (hang=True, NO floor shadow)
    sn = R["stone"]
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]

    # Carved Ashlar Stone Wall Niche Frame (x=4..27, y=4..27)
    # Slim 2px 3/4 top stone edge
    c.rect(4, 4, 27, 5, sn[4])
    c.hline(5, 26, 4, sn[5])
    # Stone ashlar surround front
    c.rect(4, 6, 27, 27, sn[2])
    c.vline(4, 6, 27, sn[3])
    c.hline(4, 27, 15, sn[1])
    c.vline(15, 6, 9, sn[1])
    c.vline(16, 24, 27, sn[1])

    # Deep Recessed Secret Mechanism Cavity (x=8..23, y=9..23)
    c.rect(8, 9, 23, 23, ku[0])
    c.hline(8, 23, 23, sn[4])  # bottom interior stone sill lit from top-left!
    c.vline(23, 9, 23, sn[3])

    # Half-slid false stone cover block tucked at left side of cavity (x=8..11, y=10..22)
    c.rect(8, 10, 11, 22, sn[1])
    c.vline(11, 10, 22, sn[3])

    # Visible Interlocking Oiled Brass & Steel Gears inside Niche (x=12..22, y=10..22)
    c.ellipse(15.0, 14.0, 3.2, 3.2, ch[4])
    c.ellipse_ring(15.0, 14.0, 3.2, 3.2, ch[6], 16)
    c.px(15, 14, ku[0])
    c.ellipse(20.0, 18.0, 2.5, 2.5, st[3])
    c.px(20, 18, st[5])

    # Vertical Notched Brass Quadrant Plate + Protruding Oiled Brass Trigger Lever!
    c.rect(16, 11, 18, 22, ku[2])
    c.vline(16, 11, 22, ch[5])
    # Angled gleaming brass lever handle with crimson-lacquer grip knob (x=17..23, y=14..17)
    c.line(17, 17, 22, 14, ch[7])
    c.line(17, 18, 22, 15, ch[5])
    c.rect(21, 13, 23, 15, rd[3])
    c.px(22, 13, rd[5])
    c.px(18, 17, og[5])

    c.outline_silhouette(sn[0], 2, 2, 29, 29)
    return c


# ---------------------------------------------------------------------------
# 8. gm-w03-sec-fpl (4x3 = 64x48, Class A)
# Cold dark-marble gothic fireplace whose rear iron fireback slides open into darkness.
# ---------------------------------------------------------------------------
def make_sec_fpl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ku = R["kuro"]
    sn = R["stone"]
    st = R["steel"]
    ch = R["cha"]
    gl = R["glass"]
    cr = R["cream"]

    # 1) 3/4 Dark-Marble Hearth Floor Slab at Base (x=3..60, y=39..44)
    c.rect(3, 39, 60, 42, sn[2])
    c.hline(3, 60, 39, sn[3])
    c.hline(3, 60, 42, sn[4])
    c.rect(3, 43, 60, 44, sn[1])

    # 2) True 3/4 Dark-Marble Mantelpiece Top Shelf (x=3..60, y=5..11 -> 7px deep parallel top!)
    c.rect(3, 5, 60, 11, ku[3])
    c.hline(3, 60, 5, ku[4])
    # Subtle pale marble veining across dark slate top
    c.line(11, 7, 17, 9, ku[5])
    c.line(41, 6, 48, 9, ku[5])
    c.hline(3, 60, 11, st[4])  # crisp front marble lip!
    # Small antique brass mantel clock on left + pale skull curio on right of mantel (y=2..8)
    c.rect(9, 4, 13, 8, ch[4])
    c.rect(10, 5, 12, 7, cr[5])
    c.px(11, 3, ch[6])
    c.rect(50, 5, 53, 8, cr[4])
    c.px(51, 5, cr[6])
    c.px(51, 7, ku[1])

    # 3) Carved Gothic Dark-Marble Surround & Fluted Side Pilasters (x=5..58, y=12..40)
    c.rect(5, 12, 58, 40, ku[2])
    c.hline(5, 58, 12, ku[1])  # mantel overhang shadow
    # Fluted marble pilasters left (x=6..13) & right (x=50..57)
    for px0 in (6, 50):
        c.rect(px0, 14, px0 + 7, 40, ku[3])
        c.vline(px0 + 1, 15, 39, ku[4])
        c.vline(px0 + 4, 15, 39, ku[2])
        c.vline(px0 + 6, 15, 39, ku[1])
        c.hline(px0, px0 + 7, 14, sn[3])
    # Carved gothic frieze band & brass crest above firebox (x=15..48, y=13..17)
    c.frame(15, 13, 48, 16, ku[4])
    c.rect(30, 14, 33, 15, ch[5])

    # 4) Wide Firebox Cavity (x=15..48, y=18..40):
    # Left Half (x=15..29): Cast-Iron Bat-Relief Fireback Slid Aside on Iron Track!
    c.rect(15, 18, 29, 39, ku[2])
    c.frame(16, 19, 28, 38, ku[3])
    # Bat/crest iron relief on slid fireback + vertical grip groove on right edge
    c.hline(19, 25, 26, ku[4])
    c.px(22, 25, st[4])
    c.vline(29, 18, 39, st[4])  # exposed polished edge of sliding iron panel!
    # Cold grey ash pile & pushed-aside brass/iron andiron on left hearth
    c.ellipse(20.0, 39.0, 4.0, 1.5, sn[3])
    c.vline(17, 35, 40, ch[5])
    c.px(17, 34, ch[7])

    # Right Half (x=30..48, y=18..39): Pitch-Dark Open Secret Passageway!
    c.rect(30, 18, 48, 39, R["ink"][0])
    # Iron slide-track rail across firebox floor
    c.hline(15, 48, 39, st[3])
    # Descending secret stone stairs leading down into the eerie passage!
    c.rect(32, 35, 46, 37, sn[2])
    c.rect(34, 32, 46, 34, sn[1])
    c.rect(36, 29, 46, 31, sn[0])
    # Faint eerie moonlight-cyan draft / lantern glint deep inside the dark passage
    c.vline(42, 22, 26, gl[2])
    c.px(42, 23, gl[4])
    # Right brass andiron standing outside right side of opening
    c.vline(47, 35, 40, ch[5])
    c.px(47, 34, ch[7])

    c.outline_silhouette(ku[0], 1, 1, 62, 45)
    c.shadow_under(4, 61, 45, 46, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w03-sec-box (2x2 = 32x32, Class B)
# Small etched silver puzzle lockbox resting on dark velvet table.
# ---------------------------------------------------------------------------
def make_sec_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    mp = R["maple"]
    rd = R["red"]
    ch = R["cha"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    nv = R["navy"]

    # Dark Mahogany Parlor Stand Legs (y=21..28)
    for lx in (6, 23):
        c.rect(lx, 22, lx + 2, 28, dw[2])
        c.vline(lx, 22, 28, wd[3])
    c.hline(8, 23, 25, dw[2])

    # Velvet-Draped 3/4 Parlor Tabletop & Scalloped Front Skirt (x=4..27, y=12..23)
    c.rect(4, 12, 27, 19, mp[2])
    c.hline(4, 27, 12, rd[2])
    c.hline(4, 27, 19, rd[3])  # crisp front edge of velvet table
    # Draped burgundy velvet skirt & golden corner tassels (y=20..23)
    c.rect(4, 20, 27, 22, mp[1])
    c.hline(5, 26, 23, ch[5])  # gold bullion trim
    c.vline(5, 20, 24, ch[6])
    c.vline(26, 20, 24, ch[6])

    # Etched Antique-Silver Puzzle Lockbox Resting on Center of Table (x=9..22, y=6..17)
    # 1px contact shadow on velvet cloth
    c.rect(10, 17, 23, 18, mp[0])
    # 3/4 Silver Puzzle Lid Top Plane (y=6..11 -> 6px deep parallel top!)
    c.rect(9, 6, 22, 11, cw[3])
    c.frame(9, 6, 22, 11, wh[5])
    c.rect(11, 7, 20, 10, nv[1])  # dark niello/sapphire puzzle inlay panel
    # Three tiny rotating golden cipher rings set into lid top!
    for dx in (12, 15, 18):
        c.rect(dx, 8, dx + 1, 9, ch[7])
    c.hline(9, 22, 11, wh[6])  # gleaming front silver edge

    # Front Silver Elevation of Puzzle Box (y=12..16)
    c.rect(9, 12, 22, 16, st[4])
    c.vline(9, 12, 16, cw[4])
    c.vline(22, 12, 16, st[2])
    # Etched silver filigree & central ruby seal lock
    c.hline(11, 20, 14, cw[5])
    c.rect(15, 13, 16, 15, wh[6])

    c.outline_silhouette(dw[0], 2, 4, 29, 29)
    # Re-pop tiny glowing crimson ruby lock indicator on front of silver puzzle box
    c.px(15, 14, rd[4])
    c.px(16, 14, rd[5])

    c.shadow_under(6, 27, 29, 30, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w03-sec-mir (2x4 = 32x64, Class A)
# Tall gilded gothic mirror swung ajar revealing faint torchlight behind.
# ---------------------------------------------------------------------------
def make_sec_mir() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw = R["darkwood"]
    wd = R["wood"]
    sn = R["stone"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # 1) Tall Carved Gothic Wall-Casing & Stone Threshold (x=4..27, y=4..60)
    # True 3/4 Rectangular Top Cornice Cap (y=4..9 -> 6px deep parallel top!)
    c.rect(4, 4, 27, 9, wd[3])
    c.hline(4, 27, 4, wd[4])
    c.hline(4, 27, 9, ch[5])  # gilded cornice trim!
    # Outer vertical casing jambs
    c.rect(4, 10, 6, 57, dw[2])
    c.rect(25, 10, 27, 57, dw[1])
    # Stone threshold step at bottom (y=56..60)
    c.rect(4, 56, 27, 58, sn[2])
    c.hline(4, 27, 58, sn[3])
    c.rect(4, 59, 27, 60, sn[1])

    # 2) Narrow Open Secret Passage Gap Along Right Side (x=20..24, y=10..56)
    c.rect(20, 10, 24, 55, R["ink"][0])
    # Warm hidden torchlight glowing from behind the ajar mirror!
    c.rect(21, 22, 24, 38, rd[1])
    c.rect(22, 25, 24, 35, og[2])
    c.vline(23, 27, 33, og[4])
    # Golden torchlight spill across stone threshold at bottom-right (x=19..24, y=54..57)
    c.rect(20, 54, 24, 56, og[2])
    c.hline(21, 24, 56, og[4])

    # 3) Tall Ornate Gilded Gothic Mirror Door Swung Forward-Left Ajar! (x=5..20, y=11..58)
    # Angled 3/4 top thickness of swung gilded mirror frame (y=10..13)
    c.poly([(6, 10), (18, 11), (20, 13), (6, 12)], ch[6])
    # Right side edge thickness of swung gilded frame (x=19..20, y=13..58)
    c.rect(19, 13, 20, 58, ch[4])
    c.vline(19, 13, 58, ch[6])

    # Ornate Gilded Front Frame of Swung Mirror (x=6..18, y=12..58)
    c.rect(6, 12, 18, 58, ch[5])
    c.vline(6, 12, 58, ch[7])
    c.hline(6, 18, 12, ch[7])
    # Gothic pointed-arch filigree header inside top of mirror frame
    c.px(12, 13, og[5])
    c.hline(9, 15, 14, ch[7])

    # Reflective Moonlight-Silver Mirror Glass Pane (x=8..16, y=15..55)
    c.rect(8, 15, 16, 55, gl[2])
    c.rect(9, 16, 15, 54, gl[3])
    # Crisp diagonal Victorian mirror glass specular reflection streaks
    c.line(9, 22, 15, 16, gl[5])
    c.line(9, 23, 15, 17, cw[5])
    c.line(9, 38, 15, 32, gl[5])
    c.line(9, 39, 15, 33, gl[6])
    c.line(10, 50, 15, 45, gl[4])

    c.outline_silhouette(dw[0], 2, 2, 29, 61)
    # Re-pop warm torchlight core peeking from behind the mirror AFTER outline!
    c.vline(23, 28, 32, og[5])
    c.vline(22, 27, 33, og[4])
    c.px(22, 55, og[5])

    c.shadow_under(5, 28, 61, 62, R["asphalt"][0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w03-sec-shf", 3, 4, "Class A", make_sec_shf),
    ("gm-w03-sec-saf", 3, 3, "Class A", make_sec_saf),
    ("gm-w03-sec-lvr", 2, 3, "Class A", make_sec_lvr),
    ("gm-w03-sec-dor", 3, 4, "Class A", make_sec_dor),
    ("gm-w03-sec-trp", 2, 2, "Class B (decal)", make_sec_trp),
    ("gm-w03-sec-ped", 2, 2, "Class B", make_sec_ped),
    ("gm-w03-sec-sw1", 2, 2, "Class B (hang)", make_sec_sw1),
    ("gm-w03-sec-fpl", 4, 3, "Class A", make_sec_fpl),
    ("gm-w03-sec-box", 2, 2, "Class B", make_sec_box),
    ("gm-w03-sec-mir", 2, 4, "Class A", make_sec_mir),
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
        "GM03 Gothic Manor - Batch gm03_b09 Secret Passages, Vault Safes & Mechanisms (4x QA | gothic-manor.json)",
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

    verify_against_catalog("gm03_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
