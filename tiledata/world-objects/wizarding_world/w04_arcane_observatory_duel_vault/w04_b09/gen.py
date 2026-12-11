#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W04 batch w04_b09.

Slug: w04_arcane_observatory_duel_vault / Batch: w04_b09
Title: 비밀 통로·금서 구역·유령 회랑·석상·수호 갑주 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left light)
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
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 64) -> None:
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
                self.px_if_empty(x, y, col)

    def outline_silhouette(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w04-sec-arm (2x3 = 32x48, Class B)
# Polished steel full-plate medieval wizard-castle knight armor gripping a tall halberd on stone plinth.
# ---------------------------------------------------------------------------
def make_sec_arm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    stl = R["steel"]
    stn = R["stone"]
    rd = R["red"]
    yl = R["yellow"]
    wd = R["wood"]
    cd = R["cedar"]

    # Stepped carved stone corridor plinth (x=5..25, y=38..44)
    c.poly([(7, 38), (23, 38), (25, 41), (5, 41)], stn[5])
    c.rect(5, 42, 25, 44, stn[3])
    c.hline(7, 23, 38, stn[6])
    c.hline(5, 25, 44, stn[1])

    # Crimson knight cape visible behind armor legs & shoulders (x=9..19, y=17..35)
    c.rect(9, 17, 19, 35, rd[1])

    # Steel greaves, knee poleyns & sabatons standing on plinth (y=29..39)
    for lx in (10, 16):
        c.rect(lx, 29, lx + 2, 38, stl[3])
        c.vline(lx, 29, 38, stl[5])
        c.hline(lx, lx + 2, 32, yl[3])  # Gilded knee trim
        c.rect(lx - 1, 38, lx + 2, 39, stl[4])

    # Fauld tassets & crimson heraldic tabard belt (x=9..19, y=24..29)
    c.rect(9, 24, 19, 28, stl[3])
    c.rect(12, 25, 16, 29, rd[3])
    c.hline(9, 19, 24, yl[4])  # Golden knight belt

    # Domed polished steel cuirass breastplate & layered pauldrons (x=7..21, y=16..23)
    c.rect(9, 16, 19, 23, stl[4])
    c.vline(10, 16, 23, stl[5])
    c.vline(18, 16, 23, stl[2])
    c.px(14, 19, yl[4])  # Golden crest on chest
    # Left & right articulated shoulder pauldrons + gauntlets
    c.rect(6, 16, 8, 21, stl[5])
    c.rect(6, 22, 8, 25, stl[3])  # Left gauntlet on hip/shield guard
    c.rect(20, 16, 22, 21, stl[3])
    c.hline(20, 23, 22, stl[4])   # Right gauntlet gripping halberd!

    # Visored knight armet helmet + flowing crimson horsehair plume (x=10..18, y=6..15)
    c.poly([(11, 6), (16, 5), (18, 8), (13, 9)], rd[3])  # Plume crest
    c.px(13, 6, rd[4])
    c.ellipse(14.0, 11.5, 3.8, 3.5, stl[4])
    c.hline(11, 17, 12, stl[1])  # Dark visor slit
    c.hline(11, 16, 11, stl[6])  # Brow highlight

    # Tall oak-shafted steel Halberd held upright on right (x=23..27, y=2..39)
    c.vline(23, 4, 39, wd[3])
    c.vline(23, 2, 7, stl[5])  # Top spearhead spike
    # Crescent halberd axe blade facing right + rear beak fluke
    c.poly([(24, 7), (27, 6), (27, 12), (24, 11)], stl[4])
    c.vline(27, 6, 12, stl[6])
    c.hline(21, 22, 9, stl[4])
    c.px(23, 12, yl[4])  # Brass collar tassel

    c.shadow_under(5, 26, 45, 46, stn[1])
    c.outline_silhouette(ink)

    # Polished steel & halberd specular glints
    c.px_if_opaque(11, 17, R["white"][6])
    c.px_if_opaque(7, 17, R["white"][6])
    c.px_if_opaque(23, 3, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 2. wz-w04-sec-gar (2x3 = 32x48, Class B)
# Weathered gothic limestone perched gargoyle statue crouching atop a carved castle pedestal.
# ---------------------------------------------------------------------------
def make_sec_gar() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    gls = R["glass"]

    # Gothic carved limestone castle pedestal (x=6..25, y=26..44)
    c.poly([(8, 26), (23, 26), (25, 29), (6, 29)], stn[5])
    c.hline(8, 23, 26, stn[6])
    c.rect(7, 30, 24, 41, stn[3])
    c.vline(7, 30, 41, stn[5])
    c.vline(24, 30, 41, stn[1])
    # Pointed Gothic blind-arch niche carved on pedestal front (x=11..20, y=32..40)
    c.rect(11, 34, 20, 40, stn[1])
    c.poly([(15.5, 31), (20, 34), (11, 34)], stn[1])
    c.vline(15, 32, 40, stn[2])
    c.rect(5, 42, 26, 44, stn[2])
    c.hline(5, 26, 42, stn[4])
    c.px(8, 41, mos[3])
    c.px(22, 29, mos[2])

    # Flared ribbed Gothic bat-wings of stone gargoyle rising behind shoulders (y=5..21)
    # Left wing (sunlit limestone)
    c.poly([(4, 6), (12, 11), (13, 21), (6, 17), (3, 11)], stn[4])
    c.line(4, 6, 12, 11, stn[6])
    c.line(6, 10, 12, 16, stn[2])
    # Right wing (shaded limestone)
    c.poly([(27, 6), (19, 11), (18, 21), (25, 17), (28, 11)], stn[2])
    c.line(27, 6, 19, 11, stn[4])
    c.line(25, 10, 19, 16, stn[1])

    # Crouching muscular stone gargoyle torso, knees & taloned claws gripping cornice (y=12..27)
    c.ellipse(15.5, 19.0, 5.2, 5.5, stn[3])
    c.ellipse(14.5, 18.0, 3.6, 4.0, stn[4])
    # Hunched knees & stone talons overhanging front cornice at y=26..27
    for kx in (10, 19):
        c.rect(kx, 20, kx + 2, 26, stn[4] if kx < 15 else stn[3])
        c.px(kx, 27, stn[5])
        c.px(kx + 2, 27, stn[5])

    # Horned grotesque gargoyle head & glowing rune eyes (x=12..19, y=9..16)
    c.line(12, 10, 10, 7, stn[5])  # Left curved horn
    c.line(19, 10, 21, 7, stn[4])  # Right curved horn
    c.ellipse(15.5, 13.0, 3.6, 3.0, stn[4])
    c.hline(14, 17, 15, stn[1])    # Snarling stone jaw
    c.px(14, 13, gls[5])           # Eerie cyan ward-eye
    c.px(17, 13, gls[5])
    c.px(13, 16, mos[3])

    c.shadow_under(5, 27, 45, 46, stn[1])
    c.outline_silhouette(ink)

    c.px_if_opaque(14, 13, gls[6])
    c.px_if_opaque(17, 13, gls[6])
    return c


# ---------------------------------------------------------------------------
# 3. wz-w04-sec-mir (3x4 = 48x64, Class C)
# Monumental ornate gold-framed standing magic mirror glowing soft radiant cyan-white mist.
# ---------------------------------------------------------------------------
def make_sec_mir() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"][0]
    yl = R["yellow"]
    og = R["orange"]
    stn = R["stone"]
    gls = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Stepped marble & clawed-gold plinth base (x=7..40, y=54..60)
    c.poly([(9, 54), (38, 54), (40, 57), (7, 57)], stn[4])
    c.rect(7, 58, 40, 60, stn[2])
    # Golden lion-paw claw feet supporting mirror pillars
    for fx in (9, 35):
        c.rect(fx, 53, fx + 3, 56, yl[4])
        c.px(fx, 56, yl[5])

    # Monumental gilded Gothic mirror outer pillars & pointed arch pediment (x=9..38, y=3..54)
    c.rect(10, 15, 37, 54, og[2])
    c.rect(11, 15, 36, 53, yl[3])
    # Pointed Gothic arch crown & tall finial spire (y=2..15)
    c.poly([(23.5, 4), (37, 15), (10, 15)], yl[3])
    c.line(23, 4, 10, 15, yl[5])
    c.line(24, 4, 37, 15, og[3])
    c.vline(23, 2, 5, yl[5])
    c.vline(10, 12, 15, yl[5])  # Left mini pinnacle
    c.vline(37, 12, 15, yl[4])  # Right mini pinnacle

    # Engraved "Erised" golden rune inscription band along upper arch (y=11..14)
    for rx in range(15, 33, 3):
        c.px(rx, 13, og[1])
        c.px(rx + 1, 12, yl[5])

    # Tall arched Enchanted Mirror Glass filled with swirling cyan-white mist (x=14..33, y=15..51)
    c.rect(14, 18, 33, 51, gls[2])
    c.poly([(23.5, 14), (33, 18), (14, 18)], gls[2])
    # Swirling radiant mist & diagonal magical reflection bands inside mirror
    c.ellipse(23.5, 33.0, 7.5, 13.0, gls[3])
    c.ellipse(23.0, 32.0, 5.5, 9.5, gls[4])
    c.ellipse(22.5, 30.0, 3.5, 6.0, gls[5])
    # Crisp diagonal glass sheen streaks
    c.line(16, 23, 25, 16, cw[5])
    c.line(16, 38, 31, 25, gls[5])
    c.line(18, 48, 31, 37, gls[4])

    # Fluted golden column shafts flanking glass
    c.vline(11, 16, 52, yl[4])
    c.vline(12, 16, 52, yl[3])
    c.vline(35, 16, 52, yl[3])
    c.vline(36, 16, 52, og[2])

    c.shadow_under(7, 41, 61, 62, stn[1])
    c.outline_silhouette(ink)

    # Post-outline ethereal mirror core glow & golden frame sparkles
    for gx, gy in ((22, 28), (23, 29), (22, 30), (19, 21), (23, 2), (11, 17)):
        c.px_if_opaque(gx, gy, wh[6])
    for gx, gy in ((24, 31), (21, 27), (26, 29)):
        c.px_if_opaque(gx, gy, gls[6])
    return c


# ---------------------------------------------------------------------------
# 4. wz-w04-sec-shf (3x3 = 48x48, Class B)
# Iron-grated dark-oak restricted library bookcase chained shut over eerie glowing ancient grimoires.
# ---------------------------------------------------------------------------
def make_sec_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    stl = R["steel"]
    kur = R["kuro"]
    yl = R["yellow"]
    rd = R["red"]
    gn = R["green"]
    gls = R["glass"]

    # 3/4 Dark-oak Gothic bookcase crown & cornice top plane (x=5..42, y=5..11)
    c.poly([(7, 5), (40, 5), (43, 9), (4, 9)], dw[4])
    c.hline(7, 40, 5, wd[4])
    c.rect(5, 10, 42, 43, dw[2])
    c.rect(4, 41, 43, 44, dw[1])
    c.hline(4, 43, 10, wd[3])

    # Small crimson-glowing warning lantern perched atop center cornice (x=22..25, y=2..6)
    c.rect(22, 3, 25, 6, rd[3])
    c.hline(21, 26, 2, kur[2])

    # Three recessed shelves packed with eerie ancient grimoires (y=12..39)
    shelf_rows = [
        (12, 19, [(9, rd), (13, dw), (17, gn), (21, R["navy"]), (26, rd), (30, wd), (34, gls)]),
        (21, 28, [(9, R["maple"]), (14, gn), (18, dw), (23, rd), (28, R["navy"]), (33, wd)]),
        (30, 38, [(9, dw), (14, rd), (19, gls), (24, wd), (29, gn), (34, R["maple"])]),
    ]
    for y0, y1, books in shelf_rows:
        c.rect(8, y0, 39, y1, dw[0])
        for bx, br in books:
            c.rect(bx, y0 + 1, bx + 3, y1, br[2])
            c.vline(bx, y0 + 1, y1, br[3])
            c.px(bx + 1, y0 + 3, yl[4] if br is not gls else gls[5])  # Spine rune
        c.hline(7, 40, y1 + 1, dw[4])

    # Wrought-iron security grate bars across front of bookcase (x=8..39, y=12..39)
    c.frame(8, 12, 39, 39, kur[2])
    c.vline(23, 12, 39, kur[2])
    c.vline(24, 12, 39, stl[2])
    for gx in range(11, 39, 4):
        c.vline(gx, 12, 39, kur[3])

    # Heavy crossed steel chains & glowing golden ward-padlock sealing the shelves!
    c.line(8, 13, 39, 38, stl[4])
    c.line(8, 14, 39, 39, stl[2])
    c.line(39, 13, 8, 38, stl[4])
    c.line(39, 14, 8, 39, stl[2])
    # Central enchanted brass & cyan-rune padlock (x=21..26, y=23..29)
    c.hline(22, 25, 23, stl[5])
    c.rect(21, 24, 26, 29, yl[3])
    c.rect(22, 25, 25, 28, yl[4])

    c.shadow_under(4, 44, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline eerie glowing grimoire runes, warning lamp & padlock sigil!
    c.px_if_opaque(23, 4, rd[5])
    c.px_if_opaque(24, 4, yl[5])
    c.px_if_opaque(23, 26, gls[6])
    c.px_if_opaque(24, 26, R["white"][6])
    c.px_if_opaque(35, 15, gls[6])
    c.px_if_opaque(20, 33, gls[6])
    return c


# ---------------------------------------------------------------------------
# 5. wz-w04-sec-pen (2x2 = 32x32, Class B)
# Rune-etched carved stone pedestal basin swirling with luminous silvery-cyan memory wisps.
# ---------------------------------------------------------------------------
def make_sec_pen() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    stn = R["stone"]
    flg = R["flagstone"]
    gls = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Carved ancient stone pedestal foot & fluted column (x=8..23, y=17..28)
    c.poly([(10, 24), (21, 24), (23, 27), (8, 27)], stn[3])
    c.hline(8, 23, 28, stn[1])
    c.hline(10, 21, 24, stn[4])
    c.rect(12, 17, 19, 24, stn[3])
    c.vline(12, 17, 24, stn[5])
    c.vline(19, 17, 24, stn[1])
    c.vline(15, 18, 23, gls[4])  # Vertical rune channel on pillar

    # Wide shallow carved stone Pensieve basin outer rim (cx=15.5, cy=13, rx=11.5, ry=5.5)
    c.ellipse(15.5, 14.2, 11.5, 5.2, stn[2])
    c.ellipse(15.5, 12.8, 11.5, 5.2, stn[4])
    c.ellipse(15.2, 12.5, 10.8, 4.6, stn[5])

    # Swirling silvery-cyan liquid memory pool inside basin!
    c.ellipse(15.5, 12.6, 8.8, 3.4, gls[2])
    c.ellipse(15.5, 12.5, 7.2, 2.6, gls[4])
    c.ellipse_ring(15.5, 12.5, 5.2, 1.8, cw[5], 28)
    c.ellipse(15.5, 12.5, 2.6, 1.0, gls[5])

    # Etched glowing runes around stone rim
    for rx, ry in ((6, 13), (9, 16), (15, 17), (21, 16), (25, 13)):
        c.px(rx, ry, gls[4])

    # Ethereal rising silvery memory thread wisp curling above liquid surface (y=4..12)
    c.line(15, 12, 14, 8, gls[5])
    c.line(14, 8, 17, 5, cw[5])
    c.px(16, 4, wh[6])

    c.shadow_under(8, 24, 29, 30, stn[1])
    c.outline_silhouette(ink)

    # Post-outline luminous memory vortex & floating wisp highlights
    for gx, gy in ((15, 12), (13, 12), (18, 13), (15, 7), (17, 5)):
        c.px_if_opaque(gx, gy, wh[6])
    c.px_if_opaque(16, 12, gls[6])
    return c


# ---------------------------------------------------------------------------
# 6. wz-w04-sec-cnd (2x3 = 32x48, Class B)
# Floating cluster of warm flickering cream wax candles hovering above a carved gothic floor base.
# ---------------------------------------------------------------------------
def make_sec_cnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    stn = R["stone"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]

    # Carved Gothic stone & wrought-iron ritual floor base below (x=7..24, y=35..44)
    c.poly([(10, 38), (21, 38), (24, 42), (7, 42)], stn[3])
    c.rect(7, 42, 24, 44, stn[2])
    c.ellipse(15.5, 38.0, 6.0, 2.2, kur[2])
    c.ellipse(15.5, 37.8, 4.2, 1.5, yl[3])  # Enchanted levitation rune ring on base
    # Wrought-iron gothic prongs curving upward (y=33..38, leaving clear air gap y=29..32!)
    for px0 in (9, 15, 22):
        c.vline(px0, 34, 38, stl[3])
        c.px(px0, 33, yl[4])

    # Five enchanted cream-wax candles hovering in mid-air at staggered heights (y=3..27)!
    # Spaced cleanly so transparent air separates them from the floor base and each other
    candles = [
        (8, 13, 22),   # Left mid-low floating candle
        (13, 6, 15),   # Upper-left tall floating candle
        (17, 17, 26),  # Center-lower floating candle
        (22, 9, 18),   # Upper-right floating candle
        (25, 20, 27),  # Far-right small floating candle
    ]
    for cx, y_top, y_bot in candles:
        # Cream wax cylinder + dripping wax tail below
        c.vline(cx, y_top, y_bot, cr[5])
        c.vline(cx + 1, y_top, y_bot, cr[3])
        c.px(cx, y_bot + 1, cr[4])  # Melting wax drip
        # Flickering warm golden-orange flame above wick
        c.px(cx, y_top - 1, og[4])
        c.px(cx + 1, y_top - 1, og[3])
        c.px(cx, y_top - 2, yl[4])
        c.px(cx, y_top - 3, yl[5])

    c.shadow_under(7, 25, 45, 46, stn[1])
    c.outline_silhouette(ink)

    # Post-outline bright candle flames & levitation rune sparks
    for cx, y_top, _ in candles:
        c.px_if_opaque(cx, y_top - 2, wh[6])
        c.px_if_opaque(cx, y_top - 1, yl[5])
    c.px_if_opaque(15, 37, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. wz-w04-sec-tap (3x3 = 48x48, Class B, hang=True)
# Rich woven crimson-and-gold gothic wall tapestry depicting a golden dragon and castle towers.
# ---------------------------------------------------------------------------
def make_sec_tap() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    # hang=True: Wall-mounted tapestry, ZERO ground drop shadow!
    ink = R["ink"][0]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    og = R["orange"]
    stn = R["stone"]
    nv = R["navy"]

    # Gilded brass hanging rod & fleur-de-lis spear finials at top (x=3..44, y=4..6)
    c.hline(4, 43, 5, yl[4])
    c.hline(4, 43, 6, og[3])
    for fx in (3, 44):
        c.vline(fx, 4, 6, yl[5])
    # Hanging tapestry sleeve loops along rod
    for lx in range(8, 41, 4):
        c.vline(lx, 5, 7, rd[3])

    # Main woven crimson-and-burgundy gothic tapestry body (x=7..40, y=8..39)
    c.rect(7, 8, 40, 39, mp[2])
    c.rect(8, 9, 39, 38, rd[2])
    # Vertical fabric fold shading subtly across tapestry
    for fx in (13, 24, 35):
        c.vline(fx, 9, 38, mp[1])
        c.vline(fx + 1, 9, 38, rd[3])
    # Ornate gold-embroidered heraldic border frame
    c.frame(9, 10, 38, 37, yl[3])
    for bx in range(10, 38, 2):
        c.px(bx, 10, yl[4])
        c.px(bx, 37, yl[4])

    # Woven midnight-sky upper field inside border (x=11..36, y=12..21)
    c.rect(11, 12, 36, 20, nv[1])
    for sx, sy in ((14, 14), (21, 13), (33, 14), (27, 16)):
        c.px(sx, sy, yl[5])  # Embroidered stars

    # Woven Scene Left: Pale-stone Wizard Castle Turrets (x=12..19, y=16..35)
    c.rect(12, 20, 18, 35, stn[4])
    c.poly([(13.5, 15), (16, 20), (11, 20)], nv[3])  # Spire cone
    c.rect(17, 24, 20, 35, stn[3])
    c.px(14, 23, yl[4])  # Glowing tower window
    c.px(18, 27, yl[4])

    # Woven Scene Right: Rearing Golden Heraldic Dragon (x=23..35, y=15..35)!
    c.poly([(25, 34), (27, 23), (31, 25), (30, 34)], yl[3])  # Dragon body
    c.poly([(27, 22), (35, 16), (34, 25)], og[4])             # Sweeping golden wing
    c.line(27, 22, 35, 16, yl[4])
    c.rect(23, 18, 27, 20, yl[4])                             # Snout facing tower
    c.hline(20, 22, 19, og[5])                                # Woven fire jet!
    c.line(30, 34, 35, 35, yl[3])                             # Coiled dragon tail

    # Triple-pointed gothic banner hem + golden silk fringe tassels at bottom (y=39..44)
    for px_c in (13, 23, 34):
        c.poly([(px_c - 4, 39), (px_c + 4, 39), (px_c, 43)], rd[2])
        c.px(px_c, 44, yl[4])
    for tx in range(8, 40, 2):
        c.px(tx, 40, yl[3])

    c.outline_silhouette(ink)

    c.px_if_opaque(21, 19, yl[5])
    c.px_if_opaque(4, 5, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 8. wz-w04-sec-gat (3x3 = 48x48, Class B)
# Ornate wrought-iron secret corridor archway gate crowned with twin carved gold crest finials.
# ---------------------------------------------------------------------------
def make_sec_gat() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    gls = R["glass"]

    # Twin carved castle limestone side piers (left x=4..11, right x=36..43, y=11..44)
    for px0 in (4, 36):
        c.poly([(px0 + 1, 11), (px0 + 6, 11), (px0 + 8, 14), (px0 - 1, 14)], stn[5])
        c.rect(px0, 15, px0 + 7, 41, stn[3])
        c.vline(px0, 15, 41, stn[5])
        c.vline(px0 + 7, 15, 41, stn[1])
        for my in (21, 28, 35):
            c.hline(px0, px0 + 7, my, stn[2])
        c.rect(px0 - 1, 42, px0 + 8, 44, stn[2])
        c.hline(px0 - 1, px0 + 8, 42, stn[4])

        # Carved Golden Winged Sphinx / Crest Finial crowning each pier (y=5..11)!
        cx_f = px0 + 3
        c.rect(cx_f - 1, 8, cx_f + 2, 11, yl[3])
        c.ellipse(cx_f + 0.5, 6.5, 1.8, 1.8, yl[4])  # Sphinx head
        c.line(cx_f - 1, 9, cx_f - 3, 6, yl[4])      # Raised golden wing
        c.line(cx_f + 2, 9, cx_f + 4, 6, og[3])

    # Ornate Gothic Wrought-Iron Double Archway Gate spanning x=12..35, y=7..43
    # Pointed Gothic iron arch header (y=7..16)
    c.line(12, 16, 23, 7, stl[3])
    c.line(12, 17, 23, 8, kur[2])
    c.line(35, 16, 24, 7, stl[3])
    c.line(35, 17, 24, 8, kur[2])
    c.vline(23, 4, 8, yl[4])  # Central golden arch spear

    # Horizontal iron lock rails & vertical spear pickets (leaving transparent gaps between bars!)
    for hy in (16, 28, 41):
        c.hline(12, 35, hy, kur[2])
        c.hline(12, 35, hy + 1, stl[2])
    for bx in (14, 17, 20, 23, 24, 27, 30, 33):
        y_top = 10 + abs(bx - 23) // 2
        c.vline(bx, y_top, 42, kur[2] if bx >= 24 else stl[3])
        c.px(bx, y_top - 1, yl[4])  # Gilded spear tip

    # Central ornate brass lock escutcheon with glowing cyan keyhole seal (x=21..26, y=26..31)
    c.rect(21, 26, 26, 31, yl[3])
    c.frame(21, 26, 26, 31, yl[4])
    c.vline(23, 28, 30, gls[5])

    c.shadow_under(3, 13, 45, 46, stn[1])
    c.shadow_under(35, 45, 45, 46, stn[1])
    c.outline_silhouette(ink)

    c.px_if_opaque(23, 28, R["white"][6])
    c.px_if_opaque(7, 6, R["white"][6])
    c.px_if_opaque(39, 6, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 9. wz-w04-sec-trp (2x2 = 32x32, Class B)
# Ancient rune-sealed stone reliquary coffer glowing warm amber along its hairline lid seam.
# ---------------------------------------------------------------------------
def make_sec_trp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    stn = R["stone"]
    flg = R["flagstone"]
    yl = R["yellow"]
    og = R["orange"]
    mos = R["moss"]

    # 3/4 Bevelled heavy stone reliquary lid (x=3..28, y=7..14)
    c.poly([(6, 7), (25, 7), (28, 12), (3, 12)], stn[4])
    c.hline(6, 25, 7, stn[6])
    c.poly([(8, 8), (23, 8), (25, 11), (6, 11)], flg[3])  # Raised bevel tablet
    c.rect(3, 13, 28, 14, stn[3])
    # Carved golden rune clasps strapping lid
    for cx0 in (9, 21):
        c.vline(cx0, 8, 14, yl[3])
    c.hline(14, 17, 9, og[4])  # Carved sun-rune on lid top

    # Hairline glowing warm-amber relic seam between stone lid and coffer body (y=15)!
    c.hline(4, 27, 15, og[4])
    c.hline(8, 23, 15, yl[4])

    # Carved Gothic stone reliquary coffer body & corner block feet (x=4..27, y=16..27)
    c.rect(4, 16, 27, 26, stn[3])
    c.vline(4, 16, 26, stn[5])
    c.vline(27, 16, 26, stn[1])
    # Three recessed Gothic niche panels across front face
    for nx in (7, 14, 21):
        c.rect(nx, 18, nx + 3, 24, stn[1])
        c.vline(nx + 1, 19, 23, stn[2])
    c.px(15, 20, yl[4])  # Central golden seal boss
    # Corner stone feet & ancient moss
    c.rect(3, 25, 8, 27, stn[2])
    c.rect(23, 25, 28, 27, stn[2])
    c.px(5, 25, mos[3])
    c.px(25, 24, mos[2])

    c.shadow_under(3, 29, 28, 29, stn[1])
    c.outline_silhouette(ink)

    # Post-outline molten amber relic glow along hairline lid seam!
    for gx in (11, 14, 16, 19):
        c.px_if_opaque(gx, 15, R["white"][6] if gx in (14, 16) else yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. wz-w04-sec-crk (2x2 = 32x32, Class B, decal=True)
# Flat carved stone floor tile glowing subtle cyan edge runes indicating a hidden passage trigger.
# ---------------------------------------------------------------------------
def make_sec_crk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    # Flat walkable floor decal: ZERO vertical walls, ZERO drop shadow, ZERO dark ink outline!
    tar = R["tarmac"]
    lan = R["lane"]
    tl = R["teal"]
    gls = R["glass"]
    wh = R["white"]

    # Low-contrast outer stone floor collar & recessed trigger slab (x=3..28, y=3..28)
    c.rect(3, 3, 28, 28, tar[2])
    c.hline(3, 28, 3, tar[4])
    c.vline(3, 3, 28, tar[4])
    # Sunken hairline trigger seam around pressure plate (x=5..26, y=5..26)
    c.frame(5, 5, 26, 26, tar[0])
    c.rect(6, 6, 25, 25, tar[3])
    c.hline(6, 25, 25, lan[1])  # Sunlit inner south/east lip of sunken seam

    # Subtle cyan magic leaking along the sunken trigger seam!
    for sx in range(8, 24, 3):
        c.px(sx, 5, gls[4])
        c.px(sx + 1, 26, tl[4])
        c.px(5, sx + 1, gls[4])
        c.px(26, sx, tl[4])

    # Weathered hairline floor crack & central etched arcane compass/eye rune
    c.line(7, 9, 11, 12, tar[1])
    c.line(24, 21, 20, 19, tar[1])
    c.ellipse_ring(15.5, 15.5, 5.2, 5.2, tl[3], 24)
    c.line(12, 15, 19, 15, gls[4])
    c.line(15, 12, 15, 19, gls[4])
    c.px(15, 15, wh[6])
    c.px(16, 15, gls[6])
    # Four tiny glowing corner trigger runes
    for cx0, cy0 in ((8, 8), (23, 8), (8, 23), (23, 23)):
        c.px(cx0, cy0, gls[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w04-sec-arm", 2, 3, "Class B", make_sec_arm),
    ("wz-w04-sec-gar", 2, 3, "Class B", make_sec_gar),
    ("wz-w04-sec-mir", 3, 4, "Class C", make_sec_mir),
    ("wz-w04-sec-shf", 3, 3, "Class B", make_sec_shf),
    ("wz-w04-sec-pen", 2, 2, "Class B", make_sec_pen),
    ("wz-w04-sec-cnd", 2, 3, "Class B", make_sec_cnd),
    ("wz-w04-sec-tap", 3, 3, "Class B", make_sec_tap),
    ("wz-w04-sec-gat", 3, 3, "Class B", make_sec_gat),
    ("wz-w04-sec-trp", 2, 2, "Class B", make_sec_trp),
    ("wz-w04-sec-crk", 2, 2, "Class B", make_sec_crk),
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
    cell_w, cell_h = 328, 412
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W04 Wizarding World - Batch w04_b09 Secret Corridors, Restricted Library & Guardians (4x QA)",
        fill=(244, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 29, 38, 255),
            outline=(86, 70, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 280
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 44, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 53, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 70, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 70, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 98, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 50, 255), outline=(122, 102, 110, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 168, 160, 255))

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
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("w04_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
