#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC03 batch mc03_b03.

Slug: mc03_quad_plaza_transit_fest / Batch: mc03_b03
Title: 캠퍼스 정문·경비초소·차단기·교명석 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "mc03_b03"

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
    """Crisp pixel-art canvas strictly locked to fable-city.json RGBA tuples."""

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

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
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
# 1. mc-w03-gat-pil (2x4 = 32x64, Class C)
# Monumental red-brick and granite university main gate pillar topped with a bronze lantern cap.
# ---------------------------------------------------------------------------
def make_gat_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    br = R["brick"]
    stn = R["stone"]
    con = R["concrete"]
    kr = R["kuro"]
    ch = R["cha"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Stepped granite base plinth (x=5..26, y=50..59)
    c.rect(5, 55, 26, 56, con[5])
    c.rect(5, 57, 26, 59, con[3])
    c.rect(5, 57, 15, 59, con[4])
    c.rect(6, 50, 25, 51, stn[5])
    c.rect(6, 52, 25, 54, stn[3])
    c.rect(6, 52, 14, 54, stn[4])

    # Main Red-Brick Column Shaft with Granite Quoining & Belt Bands (x=7..24, y=18..49)
    c.rect(7, 18, 24, 49, br[3])
    c.rect(7, 18, 12, 49, br[4])
    c.vline(24, 18, 49, br[1])
    # Staggered brick courses & mortar ticks
    for r_i, by in enumerate(range(20, 49, 3)):
        c.hline(7, 24, by, br[1])
        off = 3 if r_i % 2 == 1 else 0
        for mx in range(9 + off, 24, 5):
            c.vline(mx, by, min(49, by + 2), stn[3])
        # Alternating pale granite corner quoins left & right
        if r_i % 2 == 0:
            c.rect(7, by + 1, 9, min(49, by + 2), stn[5])
            c.rect(22, by + 1, 24, min(49, by + 2), stn[3])

    # Carved granite belt course at y=42..43
    c.hline(7, 24, 42, stn[5])
    c.hline(7, 24, 43, stn[3])

    # Inlaid Navy & Gold University Crest Plaque on Pillar Front (x=11..20, y=26..36)
    c.rect(10, 25, 21, 37, stn[5])
    c.rect(11, 26, 20, 36, nv[1])
    c.rect(12, 27, 19, 35, nv[2])
    c.poly([(13, 28), (18, 28), (18, 32), (15.5, 34.5), (13, 32)], yl[4])
    c.rect(14, 29, 17, 31, nv[3])
    c.hline(14, 17, 30, wh[6])

    # Overhanging 3/4 Carved Granite Capital Slab (x=5..26, y=13..18)
    c.rect(5, 13, 26, 15, stn[5])
    c.hline(5, 26, 13, stn[6])
    c.hline(5, 26, 16, stn[3])
    c.hline(6, 25, 17, stn[2])
    c.hline(7, 24, 18, br[0])  # deep eave shadow under capital

    # Ornate Bronze Gate Lantern Mount (x=11..20, y=4..12)
    c.rect(11, 12, 20, 13, ch[3])
    c.hline(12, 19, 11, kr[3])
    c.rect(12, 6, 19, 10, og[3])
    # Bronze pyramid lantern roof & finial spike
    c.poly([(10, 6), (15.5, 3), (21, 6)], kr[3])
    c.hline(11, 16, 5, ch[5])
    c.px(15, 2, ch[6])

    # Side wrought-iron gate hinge lugs on right side (x=25..26)
    for hy in (24, 45):
        c.rect(25, hy, 26, hy + 1, kr[2])

    c.outline_silhouette(br[0], 3, 1, 28, 61)
    c.shadow_under(7, 28, 59, 61, sh)

    # Warm glowing bronze lantern core drawn AFTER outline_silhouette
    c.rect(13, 7, 18, 10, og[4])
    c.rect(14, 7, 17, 9, yl[4])
    c.rect(14, 8, 16, 9, yl[5])
    c.px(15, 8, wh[6])
    c.vline(15, 6, 10, kr[2])  # thin bronze lantern mullion

    return c


# ---------------------------------------------------------------------------
# 2. mc-w03-gat-bth (3x3 = 48x48, Class B)
# Compact campus security guardhouse booth with sliding glass window, desk monitor, and overhanging roof.
# ---------------------------------------------------------------------------
def make_gat_bth() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kr = R["kuro"]
    st = R["steel"]
    cw = R["coolwhite"]
    con = R["concrete"]
    br = R["brick"]
    stn = R["stone"]
    nv = R["navy"]
    gl = R["glass"]
    tl = R["teal"]
    cd = R["cedar"]
    yl = R["yellow"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Overhanging 3/4 Flat Insulated Roof Slab + Rooftop AC Unit (x=3..44, y=3..14)
    c.rect(4, 4, 43, 10, st[4])
    c.hline(4, 43, 4, cw[5])
    c.vline(4, 4, 10, st[5])
    c.rect(6, 5, 41, 9, st[3])
    # Compact rooftop AC condenser unit (x=28..38, y=3..8)
    c.rect(28, 3, 38, 5, cw[4])
    c.hline(28, 38, 3, wh[6])
    c.rect(28, 6, 38, 8, cw[2])
    c.ellipse(31.5, 7.0, 2.0, 1.2, kr[1])  # fan grille
    c.vline(35, 6, 8, st[3])
    c.vline(37, 6, 8, st[3])

    # Navy campus security fascia header band (x=3..44, y=11..14)
    c.rect(3, 11, 44, 14, nv[2])
    c.hline(3, 44, 11, nv[4])
    # Gold shield badge + crisp white fascia bar ("SECURITY")
    c.rect(10, 12, 12, 13, yl[4])
    for sx in range(15, 31, 2):
        c.px(sx, 12, wh[6])
        c.px(sx, 13, cw[4])

    # Main Guardhouse Cabin Body (x=6..41, y=15..42)
    c.rect(6, 15, 41, 42, cw[3])
    c.hline(6, 41, 15, kr[1])  # deep roof overhang shadow
    c.vline(6, 16, 41, cw[5])
    c.vline(41, 16, 41, cw[1])

    # Lower Red-Brick Wainscot Apron + Granite Sill (x=6..30, y=31..41)
    c.hline(6, 31, 31, stn[5])
    c.rect(6, 32, 30, 41, br[3])
    for ry in (34, 37, 40):
        c.hline(6, 30, ry, br[1])
        for mx in range(9 + (2 if ry == 37 else 0), 30, 5):
            c.vline(mx, ry - 2, ry - 1, br[4])
            c.px(mx + 1, ry - 1, stn[3])

    # Wide Front Sliding Glass Window & Lit Interior Desk/Monitor (x=8..29, y=17..30)
    c.rect(8, 17, 29, 30, kr[2])
    c.rect(9, 18, 28, 29, gl[1])
    # Interior warm desk counter, security officer silhouette & glowing CCTV monitor
    c.rect(9, 27, 28, 29, cd[3])
    c.hline(9, 28, 27, cd[5])
    # CCTV desktop monitor inside booth (x=12..17, y=22..26)
    c.rect(12, 22, 17, 26, kr[3])
    c.rect(13, 23, 16, 25, tl[4])
    c.px(14, 23, wh[6])
    # Clipboard & desk lamp on right side of window
    c.rect(22, 25, 25, 26, yl[4])
    # Sliding aluminum window mullion & diagonal glass reflections
    c.vline(19, 18, 29, st[5])
    c.line(10, 26, 15, 21, gl[5])
    c.line(21, 27, 26, 22, gl[4])

    # Right-Side Glazed Security Door (x=32..39, y=17..41)
    c.rect(32, 17, 39, 41, st[3])
    c.frame(32, 17, 39, 41, st[5])
    c.rect(34, 19, 37, 28, gl[2])
    c.line(34, 26, 37, 23, gl[5])
    c.px(33, 31, yl[4])  # brass door handle

    # Concrete threshold slab at base (x=5..42, y=42..43)
    c.rect(5, 42, 42, 43, con[3])
    c.hline(5, 31, 42, con[4])
    c.rect(31, 42, 40, 43, kr[1])  # rubber welcome mat

    c.outline_silhouette(kr[0], 1, 1, 46, 45)
    c.shadow_under(6, 44, 44, 45, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w03-gat-bar (3x2 = 48x32, Class B)
# Automated campus parking entry gate motor box with yellow-and-black striped barrier arm.
# ---------------------------------------------------------------------------
def make_gat_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["steel"]
    con = R["concrete"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    gr = R["green"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Concrete island anchor pad under motor pedestal (x=3..15, y=25..28)
    c.rect(3, 25, 15, 26, con[5])
    c.rect(3, 27, 15, 28, con[3])

    # Automated Gate Motor Pedestal Cabinet (x=5..13, y=7..25)
    # 3/4 dark-steel top hood cap (y=7..10)
    c.rect(5, 7, 13, 9, kr[4])
    c.hline(5, 13, 7, st[5])
    c.hline(5, 13, 10, kr[1])
    # Bright safety amber-yellow motor cabinet front (y=11..25)
    c.rect(5, 11, 13, 25, yl[3])
    c.rect(5, 11, 8, 25, yl[4])
    c.vline(5, 11, 25, yl[5])
    c.vline(13, 11, 25, og[2])
    # Dark RFID reader panel & lower service vent panel
    c.rect(7, 11, 11, 13, kr[1])
    c.rect(7, 20, 11, 23, kr[2])
    c.hline(8, 10, 21, st[4])

    # Right-side boom rest fork post (x=41..43, y=17..27)
    c.rect(40, 26, 44, 27, con[3])
    c.rect(41, 17, 42, 25, st[3])
    c.vline(41, 17, 25, st[5])
    c.px(40, 16, rd[3])
    c.px(43, 16, rd[3])

    # Circular motor hub & Horizontal Yellow-and-Charcoal Striped Barrier Boom Arm (x=9..45, y=14..17)
    c.ellipse(10.0, 15.5, 2.6, 2.6, kr[2])
    c.rect(12, 14, 45, 17, yl[4])
    for x in range(12, 46):
        is_dark = ((x - 12) // 3) % 2 == 1
        if x >= 44:
            c.vline(x, 14, 17, rd[3])
            c.px(x, 14, rd[4])
        elif is_dark:
            c.px(x, 14, kr[3])
            c.vline(x, 15, 17, kr[1])
        else:
            c.px(x, 14, yl[5])
            c.vline(x, 15, 16, yl[4])
            c.px(x, 17, og[3])

    c.px(10, 15, st[5])  # central hub bolt

    c.outline_silhouette(kr[0], 1, 5, 46, 29)
    c.shadow_under(4, 17, 28, 29, sh)
    c.shadow_under(15, 45, 27, 28, sh)

    # Glowing RFID status LED & under-boom red warning LEDs drawn AFTER outline_silhouette
    c.px(9, 12, gr[5])
    c.px(8, 12, wh[6])
    for lx in (20, 29, 38):
        c.px(lx, 18, rd[4])

    return c


# ---------------------------------------------------------------------------
# 4. mc-w03-gat-stn (3x2 = 48x32, Class B)
# Rough-hewn monumental granite campus entrance boulder inlaid with a gold-lettered name plaque.
# ---------------------------------------------------------------------------
def make_gat_stn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    con = R["concrete"]
    stn = R["stone"]
    fg = R["flagstone"]
    kr = R["kuro"]
    ch = R["cha"]
    yl = R["yellow"]
    fl = R["foliage"]
    sh = R["asphalt"][0]

    # Low flagstone monument bed plinth (x=4..43, y=24..28)
    c.rect(4, 24, 43, 25, fg[4])
    c.rect(4, 26, 43, 28, fg[2])
    for jx in range(10, 42, 7):
        c.vline(jx, 26, 28, fg[1])

    # Rough-Hewn Faceted Granite Campus Boulder (x=6..41, y=4..25)
    # Chiseled angular rock silhouette (never a smooth egg)
    rock_pts = [
        (7, 25), (6, 18), (8, 11), (13, 6), (20, 4),
        (29, 4), (36, 7), (40, 13), (41, 20), (39, 25),
    ]
    c.poly(rock_pts, con[3])
    # Sunlit upper-left 3/4 top chiseled facets
    c.poly([(8, 13), (13, 6), (20, 4), (29, 4), (33, 8), (24, 11), (13, 13)], con[5])
    c.poly([(11, 10), (15, 6), (22, 5), (26, 7), (18, 10)], con[6])
    # Mid-left granite plane
    c.poly([(6, 18), (8, 12), (16, 11), (15, 24), (7, 25)], stn[4])
    # Right-side shadowed granite facets
    c.poly([(33, 8), (36, 7), (40, 13), (41, 20), (39, 25), (32, 25), (34, 14)], con[2])
    c.poly([(36, 14), (40, 14), (41, 21), (39, 25), (35, 25)], con[1])
    # Natural chiseled granite fissures & speckle texture
    c.line(18, 6, 22, 10, con[3])
    c.line(31, 9, 35, 13, con[1])
    c.line(9, 17, 12, 21, con[2])
    for sx, sy, col in ((14, 8, stn[6]), (24, 6, stn[6]), (10, 15, con[5]), (28, 22, con[2]), (37, 18, con[3])):
        c.px(sx, sy, col)

    # Recessed Polished Black-Granite Plaque with Gold University Seal & Name (x=12..35, y=12..21)
    c.rect(12, 12, 35, 21, ch[4])
    c.hline(12, 35, 12, con[2])
    c.rect(13, 13, 34, 20, kr[0])
    c.rect(14, 14, 33, 19, kr[1])
    # Gold circular university crest on left of plaque (x=15..18, y=15..18)
    c.rect(15, 15, 17, 18, yl[4])
    c.px(16, 16, kr[1])
    c.px(15, 15, yl[5])
    # Crisp gold-engraved university name glyphs across plaque (x=20..32, y=15..18)
    for gx in (20, 23, 26, 29, 32):
        c.hline(gx, gx + 1, 15, yl[5])
        c.px(gx, 16, yl[4])
        c.hline(gx, gx + 1, 17, yl[4])
        c.px(gx + 1, 18, ch[6])

    # Small organic manicured dwarf-pine/shrub tufts flanking the boulder corners
    for bx, side in ((5, -1), (41, 1)):
        c.rect(bx - 1, 22, bx + 2, 25, fl[1])
        c.px(bx, 21, fl[4])
        c.px(bx - 1, 22, fl[5] if side < 0 else fl[3])
        c.px(bx + 1, 23, fl[3])
        c.px(bx + 2, 24, fl[2])

    c.outline_silhouette(con[0], 2, 2, 45, 30)
    c.shadow_under(6, 45, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w03-gat-blrd (3x1 = 48x16, Class A)
# Row of three brushed stainless steel pedestrian safety bollards with warm top LED rings.
# ---------------------------------------------------------------------------
def make_gat_blrd() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    sh = R["asphalt"][0]

    centers = (8, 24, 40)
    for cx in centers:
        # Circular recessed floor collar flange (y=12..14)
        c.rect(cx - 3, 13, cx + 3, 14, kr[2])
        c.hline(cx - 2, cx + 2, 12, kr[3])
        # Brushed stainless-steel cylindrical shaft (x=cx-2..cx+2, y=3..13)
        c.vline(cx - 2, 3, 13, st[4])
        c.vline(cx - 1, 2, 13, st[6])
        c.vline(cx, 2, 13, st[5])
        c.vline(cx + 1, 2, 13, st[3])
        c.vline(cx + 2, 3, 13, st[2])
        # Sunlit top-left 3/4 cap glint & dark reflective waist band
        c.hline(cx - 1, cx, 2, wh[6])
        c.hline(cx - 2, cx + 2, 9, kr[2])

    c.outline_silhouette(kr[0], 2, 0, 45, 15)
    for cx in centers:
        c.shadow_under(cx - 1, cx + 4, 14, 15, sh)
        # Warm glowing top LED safety ring drawn AFTER outline_silhouette
        c.hline(cx - 2, cx + 2, 5, og[4])
        c.hline(cx - 1, cx + 1, 5, yl[5])
        c.px(cx - 1, 5, wh[6])
        c.hline(cx - 2, cx + 2, 6, og[3])

    return c


# ---------------------------------------------------------------------------
# 6. mc-w03-gat-sgn (2x3 = 32x48, Class B)
# Modern dark-steel campus directional wayfinding totem post with multi-colored arrow blades.
# ---------------------------------------------------------------------------
def make_gat_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    st = R["steel"]
    con = R["concrete"]
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    br = R["brick"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Concrete plinth pad (x=8..23, y=41..44)
    c.rect(8, 41, 23, 42, con[5])
    c.rect(8, 43, 23, 44, con[3])

    # Monolithic dark-graphite steel totem spine (x=10..21, y=4..41)
    c.rect(10, 4, 21, 6, kr[4])  # 3/4 flat top cap
    c.hline(10, 21, 4, st[5])
    c.rect(10, 7, 21, 41, kr[2])
    c.vline(10, 7, 41, kr[4])
    c.vline(21, 7, 41, kr[1])

    # Navy university crest header block (y=7..11)
    c.rect(11, 7, 20, 11, nv[2])
    c.rect(15, 8, 16, 10, yl[4])
    c.px(15, 8, yl[5])

    # Four Multi-Colored Projecting Directional Arrow Blades
    # Blade 1 (y=13..17): Blue blade pointing LEFT ("LIBRARY / HALL")
    c.poly([(5, 15), (8, 13), (21, 13), (21, 17), (8, 17)], bl[3])
    c.hline(8, 21, 13, bl[5])
    c.px(7, 15, wh[6])
    c.hline(8, 9, 15, wh[6])
    c.hline(12, 18, 15, wh[5])

    # Blade 2 (y=19..23): Teal blade pointing RIGHT ("SCIENCE / LABS")
    c.poly([(10, 19), (23, 19), (26, 21), (23, 23), (10, 23)], tl[3])
    c.hline(10, 23, 19, tl[5])
    c.hline(12, 18, 21, wh[5])
    c.hline(22, 24, 21, wh[6])

    # Blade 3 (y=25..29): Warm Brick-Red blade pointing LEFT ("STUDENT UNION")
    c.poly([(5, 27), (8, 25), (21, 25), (21, 29), (8, 29)], br[4])
    c.hline(8, 21, 25, br[5])
    c.hline(7, 9, 27, wh[6])
    c.hline(12, 18, 27, wh[5])

    # Blade 4 (y=31..35): Amber-Orange Parking blade pointing RIGHT ("P ->")
    c.poly([(10, 31), (23, 31), (26, 33), (23, 35), (10, 35)], og[4])
    c.hline(10, 23, 31, yl[4])
    c.rect(12, 32, 14, 34, wh[6])
    c.px(13, 33, og[4])
    c.hline(17, 20, 33, wh[5])
    c.hline(22, 24, 33, wh[6])

    c.outline_silhouette(kr[0], 3, 2, 28, 46)
    c.shadow_under(9, 25, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w03-gat-cal (1x3 = 16x48, Class A)
# Tall emergency campus help-phone pillar topped with a glowing cyan beacon light and call button.
# ---------------------------------------------------------------------------
def make_gat_cal() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    nv = R["navy"]
    bl = R["blue"]
    st = R["steel"]
    con = R["concrete"]
    rd = R["red"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Concrete bolt pad (x=3..12, y=42..44)
    c.rect(3, 42, 12, 43, con[5])
    c.hline(3, 12, 44, con[3])

    # Tall Blue Emergency Help-Phone Tower Column (x=4..11, y=9..42)
    c.rect(4, 9, 11, 11, bl[4])  # 3/4 beveled top cap
    c.hline(4, 11, 9, bl[5])
    c.rect(4, 12, 11, 42, bl[3])
    c.rect(4, 12, 6, 42, bl[4])
    c.vline(11, 12, 42, nv[2])

    # Recessed Stainless Intercom & Red SOS Call Button Panel (x=5..10, y=16..24)
    c.rect(5, 16, 10, 24, st[5])
    c.vline(10, 16, 24, st[3])
    # Speaker perforations
    for sx in (6, 8):
        for sy in (18, 20):
            c.px(sx, sy, nv[1])
    # Bright red emergency call button
    c.rect(7, 22, 8, 23, rd[3])
    c.px(7, 22, rd[4])

    # Crisp vertical white "SOS" / "EMERGENCY" markings down lower blue column (y=27..38)
    for wy in (27, 28, 30, 32, 33, 35, 37):
        c.hline(7, 8, wy, wh[6])

    # Strobe beacon mount & dome base (y=4..9)
    c.hline(5, 10, 8, st[4])
    c.rect(6, 4, 9, 7, gl[4])

    c.outline_silhouette(nv[0], 1, 2, 14, 46)
    c.shadow_under(5, 13, 45, 46, sh)

    # Glowing Cyan Emergency Strobe Beacon drawn AFTER outline_silhouette
    c.rect(6, 4, 9, 7, tl[4])
    c.rect(6, 4, 8, 6, gl[6])
    c.rect(7, 5, 8, 6, wh[6])
    c.px(5, 5, gl[5])
    c.px(10, 5, tl[5])
    c.px(7, 3, gl[6])

    return c


# ---------------------------------------------------------------------------
# 8. mc-w03-gat-fnc (3x2 = 48x32, Class B)
# Red-brick base wall topped with ornate dark wrought-iron spear-tip campus perimeter fence.
# ---------------------------------------------------------------------------
def make_gat_fnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    br = R["brick"]
    stn = R["stone"]
    kr = R["kuro"]
    ch = R["cha"]
    sh = R["asphalt"][0]

    # Lower Running-Bond Red-Brick Dwarf Wall + 3/4 Limestone Coping (x=1..46, y=18..28)
    c.rect(1, 18, 46, 19, stn[5])
    c.hline(1, 46, 18, stn[6])
    c.rect(1, 20, 46, 28, br[3])
    c.hline(1, 46, 20, br[1])  # coping shadow
    for r_i, ry in enumerate((22, 25, 27)):
        c.hline(1, 46, ry, br[1])
        off = 3 if r_i % 2 == 1 else 0
        for mx in range(5 + off, 45, 6):
            c.vline(mx, ry, min(28, ry + 2), stn[3])
            c.px(mx - 2, min(28, ry + 1), br[4])

    # Left & Right Red-Brick End Piers with Carved Stone Caps (x=1..7 and x=40..46, y=10..28)
    for px0 in (1, 40):
        c.rect(px0, 13, px0 + 6, 28, br[3])
        c.rect(px0, 13, px0 + 2, 28, br[4])
        for ry in (16, 19, 22, 25):
            c.hline(px0, px0 + 6, ry, br[1])
        # 3/4 Stone Pier Cap
        c.rect(px0 - 1 if px0 > 1 else 0, 10, min(47, px0 + 7), 12, stn[5])
        c.hline(px0, px0 + 6, 10, stn[6])
        c.hline(px0, px0 + 6, 12, stn[3])

    # Ornate Dark Wrought-Iron Spear-Tip Fence Grille (x=8..39, y=5..17)
    # Top & bottom horizontal iron rails
    c.hline(8, 39, 8, kr[3])
    c.hline(8, 39, 10, kr[2])
    c.hline(8, 39, 16, kr[3])
    # Vertical iron pickets, scrollwork rings & gilded spear-tip finials
    for ix in range(10, 39, 3):
        c.vline(ix, 6, 17, kr[2])
        c.vline(ix, 7, 15, kr[4] if ix % 2 == 0 else kr[3])
        # Gilded spear-tip finial above top rail
        c.px(ix, 5, ch[6] if ix % 6 == 4 else kr[5])
        c.px(ix, 6, ch[5] if ix % 6 == 4 else kr[4])
        # Decorative iron ring motif between top double rails
        if ix + 1 <= 38:
            c.px(ix + 1, 9, kr[3])

    c.outline_silhouette(br[0], 0, 3, 47, 30)
    c.shadow_under(2, 47, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w03-gat-mir (1x3 = 16x48, Class A)
# Convex circular road-safety traffic mirror framed in bright orange on a galvanized pole.
# ---------------------------------------------------------------------------
def make_gat_mir() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    st = R["steel"]
    con = R["concrete"]
    og = R["orange"]
    rd = R["red"]
    gl = R["glass"]
    tm = R["tarmac"]
    fl = R["foliage"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Concrete curb footing & galvanized steel pole (x=7..9, y=17..44)
    c.rect(5, 42, 11, 44, con[3])
    c.hline(5, 11, 42, con[5])
    c.rect(7, 17, 9, 41, st[3])
    c.vline(7, 17, 41, st[6])
    c.vline(8, 17, 41, st[5])
    c.hline(6, 10, 18, st[4])  # pole mounting clamp collar

    # Bright Safety-Orange Visor Rim & Hooded Convex Mirror (cx=7.5, cy=10.5)
    c.ellipse(7.5, 10.5, 6.2, 6.4, rd[2])
    c.ellipse(7.5, 10.3, 6.0, 6.1, og[4])
    # Sunlit top-left orange rain visor hood
    for x in range(3, 12):
        c.px(x, 4 if 5 <= x <= 10 else 5, og[5])

    # Convex Glass Mirror Dome Showing Curved Campus Road & Tree Reflection
    c.ellipse(7.5, 10.8, 4.6, 4.7, gl[4])
    # Lower curved roadway reflection + green campus tree reflection inside convex glass
    for y in range(11, 15):
        for x in range(4, 12):
            if math.hypot((x - 7.5) / 4.5, (y - 10.8) / 4.6) <= 0.95:
                c.px(x, y, tm[2] if y >= 13 else fl[3])
    # Convex curved sky & gleaming white specular reflection arc in upper-left quadrant
    c.line(4, 10, 7, 7, gl[6])
    c.px(5, 8, wh[6])
    c.px(6, 7, wh[6])
    c.px(5, 9, wh[6])
    c.px(9, 13, wh[5])  # tiny secondary road stripe reflection

    c.outline_silhouette(st[0], 0, 2, 15, 46)
    c.shadow_ellipse(8.8, 44.5, 4.2, 1.5, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w03-gat-xwk (4x2 = 64x32, Class B, decal=True)
# Flat crisp white-painted pedestrian crosswalk zebra stripes for campus roadway.
# ---------------------------------------------------------------------------
def make_gat_xwk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wh = R["white"]
    cw = R["coolwhite"]

    # Flat painted thermoplastic zebra crosswalk stripes (decal=True: ZERO height, ZERO shadow, ZERO outline!)
    # 6 bold zebra bars across the 4-tile span with subtle low-contrast asphalt wear texture
    bar_xs = [(4, 10), (14, 20), (24, 30), (33, 39), (43, 49), (53, 59)]
    for bx0, bx1 in bar_xs:
        c.rect(bx0, 5, bx1, 26, wh[5])
        c.hline(bx0, bx1, 5, wh[6])
        c.vline(bx0, 5, 26, wh[6])
        c.hline(bx0, bx1, 26, cw[3])
        c.vline(bx1, 6, 26, cw[4])
        # Subtle road-grit / tire-wear stipple so stripes feel painted on asphalt
        for y in range(7, 25):
            for x in range(bx0 + 1, bx1):
                if (x * 7 + y * 11) % 13 == 0:
                    c.px(x, y, cw[3])
                elif (x * 5 + y * 3) % 9 == 0:
                    c.px(x, y, wh[6])

    # Crisp pedestrian crossing edge guide blocks along top (y=2..3) & bottom (y=28..29)
    for gx in range(4, 59, 6):
        c.rect(gx, 2, gx + 2, 3, wh[5])
        c.px(gx, 2, wh[6])
        c.rect(gx, 28, gx + 2, 29, wh[5])
        c.px(gx + 2, 29, cw[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w03-gat-pil", 2, 4, "Class C", make_gat_pil),
    ("mc-w03-gat-bth", 3, 3, "Class B", make_gat_bth),
    ("mc-w03-gat-bar", 3, 2, "Class B", make_gat_bar),
    ("mc-w03-gat-stn", 3, 2, "Class B", make_gat_stn),
    ("mc-w03-gat-blrd", 3, 1, "Class A", make_gat_blrd),
    ("mc-w03-gat-sgn", 2, 3, "Class B", make_gat_sgn),
    ("mc-w03-gat-cal", 1, 3, "Class A", make_gat_cal),
    ("mc-w03-gat-fnc", 3, 2, "Class B", make_gat_fnc),
    ("mc-w03-gat-mir", 1, 3, "Class A", make_gat_mir),
    ("mc-w03-gat-xwk", 4, 2, "Class B (decal)", make_gat_xwk),
]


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
    cell_w, cell_h = 360, 400
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC03 Modern Campus - Batch mc03_b03 Main Gate, Guardhouse & Security (4x QA | fable-city.json)",
        fill=(235, 232, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 30, 42, 255),
            outline=(70, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 296
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 47, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 79, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 79, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: failed objectgen_v2 verify: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog(BATCH_KEY, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
