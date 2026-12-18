#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W04 batch w04_b02.

Slug: w04_arcane_observatory_duel_vault / Batch: w04_b02
Title: 마법 결투장·훈련 인형·마법 방패·우승컵·관람석 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left lighting)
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
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "fable-city.json"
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
# 1. wz-w04-dul-dmy (2x3 = 32x48, formClass B)
# Scorched wizard dueling practice mannequin wearing iron cuirass on spinning wooden post.
# ---------------------------------------------------------------------------
def make_dul_dmy() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    cre = R["cream"]
    stl = R["steel"]
    kur = R["kuro"]
    red = R["red"]
    yel = R["yellow"]
    ora = R["orange"]

    # 3/4 Heavy cross-timber rotating base & iron swivel collar (y=36..44)
    c.ellipse(16, 42, 9.5, 2.8, dkw[2])
    c.poly([(7, 42), (16, 39), (25, 42), (16, 44)], wod[3])
    c.line(8, 41, 23, 43, ced[4])
    c.line(8, 43, 23, 41, wod[4])
    c.rect(14, 35, 17, 41, kur[2])
    c.hline(14, 17, 36, yel[3])  # Brass swivel bearing ring

    # Central vertical oak post & straw-stuffed lower torso skirt (y=26..35)
    c.rect(14, 28, 17, 35, wod[3])
    c.vline(15, 28, 35, ced[4])
    # Tufted straw bundles protruding under cuirass
    for sx, sy in ((11, 28), (13, 29), (16, 29), (19, 28)):
        c.vline(sx, sy, sy + 2, strw[4] if sx < 16 else strw[2])

    # Horizontal timber crossbar arms (x=4..27, y=16..18)
    c.rect(5, 16, 26, 18, wod[3])
    c.hline(5, 26, 16, ced[4])
    # Left arm holds a wooden practice wand angled upward (x=4..6, y=10..17)
    c.line(5, 16, 4, 10, ced[5])
    c.px(5, 16, strw[4])
    # Right arm holds a battered iron-rimmed round buckler shield (cx=25.5, cy=19, r=3.8)
    c.ellipse(25.5, 19.0, 3.6, 4.2, stl[2])
    c.ellipse(25.5, 19.0, 2.5, 3.0, red[2])
    c.px(25, 19, yel[4])

    # Battered Iron Cuirass & Shoulder Pauldrons (x=9..22, y=14..28)
    c.ellipse(10.5, 16.5, 2.8, 2.2, stl[4])
    c.ellipse(21.0, 16.5, 2.8, 2.2, stl[2])
    c.poly([(10, 15), (21, 15), (20, 27), (11, 27)], stl[3])
    c.poly([(10, 15), (15, 15), (15, 27), (11, 27)], stl[4])
    c.vline(11, 16, 26, stl[5])
    c.hline(11, 20, 23, kur[2])
    c.hline(11, 20, 26, kur[1])
    # Scorched spell-blast crater & painted red target ring on right chest
    c.ellipse(17, 20, 2.5, 2.5, kur[0])
    c.px(16, 19, red[3])
    c.px(18, 21, kur[1])

    # Stuffed burlap dummy head with stitched X-eyes & wizard practice hatband (cx=15.5, cy=9.5)
    c.ellipse(15.5, 9.5, 4.2, 4.6, strw[3])
    c.ellipse(14.8, 8.8, 3.0, 3.3, cre[4])
    c.px(14, 9, dkw[1])
    c.px(17, 9, dkw[1])
    c.hline(14, 17, 12, dkw[2])  # Stitched mouth seam
    c.hline(12, 19, 6, red[2])   # Crimson headband

    c.shadow_ellipse(16, 44, 10.0, 2.0, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline smoldering spell-impact ember & wand tip spark
    c.px_if_opaque(4, 10, R["glass"][6])
    c.px_if_opaque(17, 20, ora[5])
    c.px_if_opaque(16, 20, yel[5])
    c.px_if_opaque(12, 17, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 2. wz-w04-dul-pod (2x2 = 32x32, formClass B)
# Carved crimson-draped magic dueling referee podium holding brass bell and glowing score crystal.
# ---------------------------------------------------------------------------
def make_dul_pod() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    red = R["red"]
    mapl = R["maple"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    wht = R["white"]

    # Stepped carved dark-oak podium plinth (x=6..25, y=24..29)
    c.rect(6, 26, 25, 28, wod[2])
    c.hline(6, 25, 26, ced[4])
    c.rect(8, 13, 23, 25, wod[3])
    c.vline(8, 13, 25, ced[4])
    c.vline(23, 13, 25, dkw[1])

    # 3/4 Slanted referee lectern top deck (x=6..25, y=7..13)
    c.poly([(8, 7), (23, 7), (25, 13), (6, 13)], wod[4])
    c.hline(8, 23, 7, ced[5])
    c.hline(6, 25, 13, ced[5])

    # Crimson & gold embroidered tournament banner hanging down podium front (x=11..20, y=13..25)
    c.rect(11, 13, 20, 23, red[2])
    c.vline(11, 13, 23, yel[4])
    c.vline(20, 13, 23, ora[3])
    c.hline(12, 19, 23, yel[3])
    c.poly([(12, 23), (19, 23), (15.5, 25)], mapl[2])
    # Crossed golden wand emblem on banner
    c.line(13, 16, 18, 20, yel[4])
    c.line(18, 16, 13, 20, ora[4])

    # Referee Brass Match Bell on left of podium deck (x=9..12, y=8..11)
    c.poly([(10, 9), (11, 9), (12, 11), (9, 11)], yel[4])
    c.px(10, 8, ora[3])

    # Open parchment score scroll in center (x=13..18, y=9..11)
    c.rect(13, 9, 18, 11, R["cream"][5])
    c.hline(14, 17, 10, dkw[2])

    # Floating / Brass-cradled Glowing Cyan Score Crystal on right (x=19..23, y=4..11)
    c.hline(20, 22, 11, yel[3])
    c.poly([(21, 4), (23, 7), (21, 10), (19, 7)], gls[4])
    c.vline(21, 5, 9, tea[5])

    c.shadow_under(6, 25, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing crystal core & brass bell specular
    c.px_if_opaque(21, 6, wht[6])
    c.px_if_opaque(20, 7, gls[6])
    c.px_if_opaque(10, 10, yel[5])
    c.px_if_opaque(15, 25, yel[5])
    return c


# ---------------------------------------------------------------------------
# 3. wz-w04-dul-rck (2x2 = 32x32, formClass B)
# Velvet-lined walnut wand rack displaying six carved dueling wands and folded practice capes.
# ---------------------------------------------------------------------------
def make_dul_rck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    red = R["red"]
    mapl = R["maple"]
    nav = R["navy"]
    tea = R["teal"]
    yel = R["yellow"]
    cre = R["cream"]

    # 3/4 Carved walnut dual-tier floor stand (x=4..27, y=4..29)
    # Side upright A-frame stiles
    c.rect(5, 5, 7, 28, wod[3])
    c.vline(5, 5, 28, ced[4])
    c.rect(24, 5, 26, 28, dkw[2])
    c.vline(24, 5, 28, wod[3])
    # Top carved header bar with brass finials
    c.rect(5, 5, 26, 7, wod[4])
    c.hline(5, 26, 5, ced[5])
    c.px(6, 4, yel[4])
    c.px(25, 4, yel[3])

    # Crimson velvet backboard behind wands (x=8..23, y=8..19)
    c.rect(8, 8, 23, 19, mapl[1])
    c.hline(8, 23, 12, wod[3])  # Slotted wand guide rail

    # Six carved dueling wands resting vertically in rack (x=9, 12, 14, 17, 19, 22)
    wand_specs = [
        (9, ced[5], yel[4]),
        (12, cre[5], red[4]),
        (14, dkw[3], R["glass"][5]),
        (17, R["floorwood"][4], yel[5]),
        (19, wod[5], tea[4]),
        (22, cre[4], yel[4]),
    ]
    for wx, shaft_c, pom_c in wand_specs:
        c.vline(wx, 8, 18, shaft_c)
        c.px(wx, 18, pom_c)

    # Lower 3/4 shelf holding neatly folded practice capes (x=5..26, y=20..27)
    c.poly([(6, 19), (25, 19), (26, 22), (5, 22)], wod[4])
    c.hline(5, 26, 22, ced[4])
    c.rect(6, 23, 25, 27, dkw[1])
    # Three folded dueling practice capes (crimson, navy, emerald) with gold trim
    c.rect(8, 23, 12, 26, red[2])
    c.hline(8, 12, 24, yel[4])
    c.rect(14, 23, 18, 26, nav[2])
    c.hline(14, 18, 24, R["coolwhite"][4])
    c.rect(20, 23, 23, 26, tea[2])
    c.hline(20, 23, 24, yel[3])
    c.hline(6, 25, 27, wod[3])

    c.shadow_under(5, 26, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline faint wand-tip magic glints
    c.px_if_opaque(9, 8, yel[5])
    c.px_if_opaque(14, 8, R["glass"][6])
    c.px_if_opaque(19, 8, tea[5])
    return c


# ---------------------------------------------------------------------------
# 4. wz-w04-dul-trp (2x3 = 32x48, formClass B)
# Stepped marble plinth displaying an ornate gleaming gold winged wizard tournament trophy cup.
# ---------------------------------------------------------------------------
def make_dul_trp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wht = R["white"]
    cwh = R["coolwhite"]
    stn = R["stone"]
    red = R["red"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]

    # Stepped 3/4 white-marble tournament plinth (x=6..25, y=25..44)
    c.rect(6, 41, 25, 44, cwh[2])
    c.hline(6, 25, 41, wht[5])
    c.rect(8, 28, 23, 40, cwh[3])
    c.rect(8, 28, 15, 40, wht[4])
    c.vline(8, 28, 40, wht[5])
    # Gilded inscription plaque on marble front
    c.rect(11, 32, 20, 37, ora[3])
    c.rect(12, 33, 19, 36, yel[3])
    c.hline(13, 18, 34, ora[2])

    # 3/4 Marble plinth top & crimson velvet trophy cushion (y=23..28)
    c.poly([(9, 24), (22, 24), (24, 28), (7, 28)], wht[5])
    c.rect(10, 24, 21, 26, red[2])
    c.hline(10, 21, 24, red[3])

    # Ornate Gleaming Gold Winged Tournament Trophy Cup (y=5..24)
    # Trophy pedestal foot & stem
    c.rect(13, 22, 18, 24, ora[3])
    c.hline(13, 18, 23, yel[4])
    c.rect(15, 18, 16, 22, yel[4])
    # Deep golden chalice bowl & crown lid
    c.poly([(11, 10), (20, 10), (18, 18), (13, 18)], yel[3])
    c.poly([(11, 10), (15, 10), (15, 18), (13, 18)], yel[4])
    c.ellipse(15.5, 10, 4.8, 1.8, yel[5])
    c.vline(15, 6, 9, yel[4])
    c.px(15, 5, yel[5])

    # Sweeping Sculpted Golden Wings flanking chalice on left (x=4..11) and right (x=20..27)
    c.poly([(11, 15), (6, 9), (4, 5), (9, 11)], yel[4])
    c.line(5, 6, 10, 13, yel[5])
    c.line(6, 11, 11, 16, ora[3])

    c.poly([(20, 15), (25, 9), (27, 5), (22, 11)], ora[3])
    c.line(26, 6, 21, 13, yel[4])
    c.line(25, 11, 20, 16, ora[2])

    # Center sapphire-cyan arcane gem set in trophy chest
    c.rect(15, 13, 16, 15, gls[4])

    c.shadow_under(6, 25, 45, 46, stn[1])
    c.outline_silhouette(ink)

    # Post-outline radiant gold highlights & jewel sparkle
    c.px_if_opaque(15, 5, wht[6])
    c.px_if_opaque(5, 6, wht[6])
    c.px_if_opaque(12, 11, wht[6])
    c.px_if_opaque(13, 12, yel[5])
    c.px_if_opaque(15, 13, gls[6])
    c.px_if_opaque(13, 33, yel[5])
    return c


# ---------------------------------------------------------------------------
# 5. wz-w04-dul-bnr (2x4 = 32x64, formClass C)
# Tall brass-topped ceremonial tournament banner pole flying crimson-and-gold house heraldry.
# ---------------------------------------------------------------------------
def make_dul_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    stn = R["stone"]
    kur = R["kuro"]
    wod = R["wood"]
    ced = R["cedar"]
    red = R["red"]
    mapl = R["maple"]
    nav = R["navy"]
    tea = R["teal"]
    yel = R["yellow"]
    ora = R["orange"]

    # Heavy carved octagonal stone & iron banner base (x=9..22, y=52..60)
    c.ellipse(16, 58, 7.5, 2.5, stn[2])
    c.ellipse(16, 56.5, 6.5, 2.2, stn[4])
    c.rect(13, 52, 18, 56, kur[2])
    c.hline(13, 18, 53, yel[3])

    # Tall mahogany & brass-ringed tournament pole (x=15..16, y=5..52)
    c.vline(15, 6, 52, ced[4])
    c.vline(16, 6, 52, wod[2])
    for ry in (11, 43, 49):
        c.hline(14, 17, ry, yel[4])
    # Winged brass spear finial at pole apex (y=2..6)
    c.vline(15, 2, 5, yel[5])
    c.vline(16, 3, 5, ora[3])
    c.hline(13, 18, 5, yel[4])

    # Horizontal gilded crossbar with tassel cords (x=6..25, y=10..11)
    c.hline(6, 25, 10, yel[4])
    c.hline(6, 25, 11, ora[3])
    c.px(6, 10, yel[5])
    c.px(25, 10, yel[4])
    c.vline(6, 12, 16, yel[3])
    c.vline(25, 12, 16, ora[3])

    # Hanging 4-House Tournament Heraldry Banner with swallowtail tails (x=8..23, y=12..46)
    c.rect(8, 12, 23, 39, red[2])
    # Vertical fabric fold shading
    c.vline(9, 12, 39, red[3])
    c.vline(10, 12, 39, red[3])
    c.vline(21, 12, 39, mapl[2])
    c.vline(22, 12, 39, mapl[1])
    # Gold embroidered border
    c.vline(8, 12, 43, yel[4])
    c.vline(23, 12, 43, ora[3])
    c.hline(8, 23, 12, yel[4])

    # Twin swallowtail banner points at bottom (y=40..46)
    c.poly([(8, 39), (14, 39), (11, 45)], red[2])
    c.poly([(17, 39), (23, 39), (20, 45)], mapl[2])
    c.px(11, 46, yel[4])
    c.px(20, 46, yel[4])

    # Central 4-House Quartered Crest Shield embroidered inside banner (x=11..20, y=17..29)
    c.frame(11, 17, 20, 28, yel[4])
    c.rect(12, 18, 15, 22, red[3])   # Crimson house
    c.rect(16, 18, 19, 22, tea[3])   # Emerald house
    c.rect(12, 23, 15, 27, yel[3])   # Gold house
    c.rect(16, 23, 19, 27, nav[2])   # Sapphire house
    c.hline(12, 19, 22, yel[4])
    c.vline(15, 18, 27, yel[4])

    c.shadow_ellipse(16, 60, 8.0, 1.8, stn[1])
    c.outline_silhouette(ink)

    # Post-outline finial & gold heraldry glints
    c.px_if_opaque(15, 2, R["white"][6])
    c.px_if_opaque(15, 22, yel[5])
    c.px_if_opaque(11, 46, yel[5])
    return c


# ---------------------------------------------------------------------------
# 6. wz-w04-dul-shd (3x2 = 48x32, formClass B)
# Pair of runic stone dueling-ring boundary pillars projecting a shimmering cyan ward spark.
# ---------------------------------------------------------------------------
def make_dul_shd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    stn = R["stone"]
    con = R["concrete"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    wht = R["white"]

    def draw_ward_pillar(cx: int) -> None:
        # 3/4 Stepped stone plinth (y=22..28)
        c.rect(cx - 5, 25, cx + 5, 28, stn[2])
        c.hline(cx - 5, cx + 5, 25, stn[4])
        c.rect(cx - 4, 12, cx + 4, 24, con[2])
        c.rect(cx - 4, 12, cx - 1, 24, con[4])
        c.vline(cx - 4, 12, 24, con[5])
        c.hline(cx - 4, cx + 4, 12, yel[3])
        c.hline(cx - 4, cx + 4, 23, ora[3])
        # Faceted glowing cyan crystal apex mounted atop stone obelisk (y=5..11)
        c.poly([(cx, 5), (cx + 3, 9), (cx, 12), (cx - 3, 9)], gls[3])
        c.poly([(cx, 5), (cx, 12), (cx - 3, 9)], gls[5])

    draw_ward_pillar(10)
    draw_ward_pillar(37)

    # Shimmering cyan ward barrier arc linking left pillar crystal (13,9) to right crystal (34,9)
    for x in range(13, 35):
        arc_y = int(round(9.0 - 2.2 * math.sin((x - 13) * math.pi / 21.0)))
        c.px(x, arc_y, gls[4])
        c.px(x, arc_y + 1, tea[3])

    c.shadow_under(5, 15, 29, 30, stn[1])
    c.shadow_under(32, 42, 29, 30, stn[1])
    c.outline_silhouette(ink)

    # Post-outline crackling cyan ward beam, crystal cores, and glowing pillar runes!
    for x in range(14, 34):
        arc_y = int(round(9.0 - 2.2 * math.sin((x - 13) * math.pi / 21.0)))
        c.px_if_opaque(x, arc_y, wht[6] if x % 3 == 0 else gls[6])
    for cx in (10, 37):
        c.px_if_opaque(cx - 1, 8, wht[6])
        c.px_if_opaque(cx, 8, gls[6])
        # Glowing cyan etched runes down stone shaft
        c.px_if_opaque(cx, 15, gls[6])
        c.px_if_opaque(cx, 16, tea[4])
        c.px_if_opaque(cx, 19, gls[6])
        c.px_if_opaque(cx, 20, tea[4])
    return c


# ---------------------------------------------------------------------------
# 7. wz-w04-dul-blc (4x2 = 64x32, formClass B)
# Two-tier carved oak wizard arena spectator bench cushioned with crimson velvet pads.
# ---------------------------------------------------------------------------
def make_dul_blc() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    red = R["red"]
    mapl = R["maple"]
    yel = R["yellow"]
    ora = R["orange"]

    # Upper Tier (Rear elevated spectator row: x=5..58, y=4..16)
    c.rect(5, 4, 58, 16, wod[3])
    c.hline(5, 58, 4, ced[5])
    # Plush tufted crimson velvet seat pads on upper tier (y=6..10)
    c.rect(7, 6, 56, 10, red[2])
    c.hline(7, 56, 6, red[3])
    c.hline(7, 56, 10, yel[3])  # Gold piping along seat lip
    for tx in range(11, 55, 6):
        c.px(tx, 8, mapl[1])
        c.vline(tx + 3, 6, 10, mapl[2])
    # Upper tier dark-oak riser slats (y=11..15)
    c.rect(7, 11, 56, 15, dkw[2])
    for sx in range(10, 55, 4):
        c.vline(sx, 11, 15, dkw[1])

    # Lower Tier (Forward stepped spectator row: x=3..60, y=15..28)
    c.poly([(5, 15), (58, 15), (60, 21), (3, 21)], wod[4])
    # Plush crimson velvet cushion pads on lower tier (x=6..57, y=16..20)
    c.rect(6, 16, 57, 20, red[2])
    c.hline(6, 57, 16, red[3])
    c.hline(6, 57, 20, yel[4])  # Gold piping along lower seat lip
    for tx in range(10, 56, 6):
        c.px(tx, 18, mapl[1])
        c.vline(tx + 3, 16, 20, mapl[2])

    # Front carved oak apron & sturdy arena feet (y=21..28)
    c.rect(4, 21, 59, 26, wod[3])
    c.hline(4, 59, 21, ced[4])
    for px0 in (7, 20, 33, 46):
        c.rect(px0, 22, px0 + 9, 25, dkw[2])
        c.px(px0 + 4, 23, ora[3])
    for fx0 in (4, 29, 55):
        c.rect(fx0, 26, fx0 + 4, 28, wod[2])

    # Stepped carved oak side cheek-walls at left (x=3..6) and right (x=57..60)
    c.poly([(4, 4), (6, 4), (6, 28), (3, 28), (3, 16)], wod[4])
    c.vline(3, 16, 28, ced[5])
    c.poly([(57, 4), (59, 4), (60, 16), (60, 28), (57, 28)], dkw[2])

    c.shadow_under(4, 59, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline brass shield studs on side cheeks
    c.px_if_opaque(5, 19, yel[5])
    c.px_if_opaque(58, 19, yel[4])
    return c


# ---------------------------------------------------------------------------
# 8. wz-w04-dul-brz (2x2 = 32x32, formClass B)
# Fluted stone tournament brazier crackling with bright magical cyan-and-gold sparks.
# ---------------------------------------------------------------------------
def make_dul_brz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    stn = R["stone"]
    con = R["concrete"]
    kur = R["kuro"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    wht = R["white"]

    # Stepped octagonal stone pedestal & fluted stem (y=19..28)
    c.ellipse(16, 27, 8.5, 2.4, stn[2])
    c.ellipse(16, 26, 7.2, 2.0, con[3])
    c.rect(12, 19, 19, 26, con[2])
    for fx in (12, 14, 16, 18):
        c.vline(fx, 19, 25, con[4] if fx <= 15 else stn[2])

    # Wide 3/4 fluted stone & brass-rimmed brazier bowl (cx=16, cy=15)
    c.ellipse(16, 16, 10.5, 4.8, stn[2])
    c.ellipse(16, 15, 10.2, 4.2, con[3])
    c.ellipse(16, 13.5, 10.8, 3.6, yel[3])
    c.ellipse(16, 13.5, 9.2, 2.8, kur[1])
    # Brass studs around stone collar
    for bx in (8, 12, 16, 20, 23):
        c.px(bx, 16, yel[4] if bx <= 16 else ora[3])

    # Magical cyan & golden flame tongues silhouette body (y=4..14)
    c.poly([(10, 13), (12, 7), (15, 10), (16, 4), (19, 9), (21, 6), (22, 13)], tea[3])
    c.poly([(12, 13), (14, 9), (16, 6), (18, 10), (20, 13)], gls[4])

    c.shadow_ellipse(16, 29, 9.0, 1.8, stn[1])
    c.outline_silhouette(ink)

    # Post-outline vivid cyan-and-gold magical flames & crackling sparks!
    flame_px = [
        (16, 5, yel[5]), (16, 6, wht[6]), (16, 7, gls[6]), (15, 8, tea[5]),
        (12, 8, yel[4]), (13, 9, yel[5]), (14, 10, wht[6]), (15, 11, gls[6]),
        (20, 8, gls[6]), (19, 10, yel[5]), (17, 10, yel[4]), (17, 11, ora[4]),
        (13, 12, tea[4]), (15, 12, wht[6]), (16, 12, yel[5]), (18, 12, gls[5]),
        (11, 13, ora[4]), (14, 13, gls[6]), (17, 13, yel[4]), (20, 13, tea[4]),
    ]
    for fx, fy, fcol in flame_px:
        c.px_if_opaque(fx, fy, fcol)
    return c


# ---------------------------------------------------------------------------
# 9. wz-w04-dul-crst (2x2 = 32x32, formClass B, hang=true)
# Wall-mounted gilded wooden dueling club shield crest with crossed wands and laurel.
# ---------------------------------------------------------------------------
def make_dul_crst() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wod = R["wood"]
    ced = R["cedar"]
    red = R["red"]
    nav = R["navy"]
    fol = R["foliage"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]

    # Crossed carved dueling wands extending diagonally behind shield corners — NO ground shadow (hang=true)
    c.line(5, 5, 26, 25, ced[4])
    c.line(26, 5, 5, 25, cre[5])

    # Carved heater-shield wooden backing & gilded brass border (x=8..23, y=5..27)
    shield_outer = [(8, 6), (23, 6), (23, 17), (15.5, 27), (8, 17)]
    shield_inner = [(10, 8), (21, 8), (21, 16), (15.5, 24), (10, 16)]
    c.poly(shield_outer, yel[3])
    c.hline(8, 23, 6, yel[4])
    c.poly(shield_inner, red[2])
    # Quartered navy & crimson heraldic field inside shield
    c.rect(16, 8, 20, 15, nav[2])
    c.poly([(10, 16), (15, 16), (15, 23)], nav[2])
    c.vline(15, 8, 23, yel[4])
    c.hline(10, 21, 15, yel[4])

    # Golden & emerald laurel wreath arcs embracing center of shield
    for ly in range(11, 19):
        lx_off = 3 if 13 <= ly <= 16 else 2
        c.px(15 - lx_off, ly, fol[4])
        c.px(16 + lx_off, ly, fol[3])

    # Foreground crossed gold wand symbol in shield heart
    c.line(13, 12, 18, 18, yel[5])
    c.line(18, 12, 13, 18, yel[4])

    c.outline_silhouette(ink)

    # Post-outline spell-spark tips on crossed wands & gold crest highlight
    c.px_if_opaque(5, 5, R["glass"][6])
    c.px_if_opaque(26, 5, yel[5])
    c.px_if_opaque(15, 15, R["white"][6])
    c.px_if_opaque(10, 6, yel[5])
    return c


# ---------------------------------------------------------------------------
# 10. wz-w04-dul-rng (4x2 = 64x32, formClass B, decal=true)
# Flat glowing golden-rune rectangular dueling lane chalked on polished flagstones.
# ---------------------------------------------------------------------------
def make_dul_rng() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    asp = R["asphalt"]
    pav = R["pavement"]
    kur = R["kuro"]
    yel = R["yellow"]
    ora = R["orange"]
    strw = R["straw"]
    cre = R["cream"]
    gls = R["glass"]

    # Flat walkable polished dark-slate flagstone strip (x=2..61, y=3..28)
    c.rect(3, 3, 60, 28, kur[1])
    c.rect(2, 4, 61, 27, asp[1])
    c.hline(3, 60, 3, pav[2])
    # Subtle flagstone tile grid joints
    for gx in range(10, 60, 8):
        c.vline(gx, 4, 27, asp[0])
    for gy in (11, 19):
        c.hline(3, 60, gy, asp[0])

    # Glowing Golden-Rune Double Rectangular Dueling Lane Boundary (x=4..59, y=5..26)
    c.frame(4, 5, 59, 26, ora[3])
    c.frame(6, 7, 57, 24, yel[4])
    # Glowing rune ticks between outer and inner boundary rails
    for rx in range(8, 56, 4):
        c.px(rx, 6, yel[5] if rx % 8 == 0 else strw[4])
        c.px(rx + 1, 25, yel[4] if rx % 8 == 0 else ora[3])

    # Left & Right Duelist Starting Circles (cx=13 and cx=50, cy=15.5)
    for dcx, dir_s in ((13, 1), (50, -1)):
        c.ellipse_ring(dcx, 15.5, 4.8, 4.8, ora[3], 32)
        c.ellipse_ring(dcx, 15.5, 3.5, 3.5, yel[4], 24)
        c.px(dcx, 15, cre[5])
        c.px(dcx, 16, yel[5])
        # Directional chalk arrow pointing toward center clash line
        ax0 = dcx + dir_s * 6
        c.hline(min(ax0, ax0 + dir_s * 4), max(ax0, ax0 + dir_s * 4), 15, yel[4])
        c.px(ax0 + dir_s * 3, 14, ora[3])
        c.px(ax0 + dir_s * 3, 16, ora[3])

    # Center Clash Line & Arcane Mandala Diamond (cx=31.5, cy=15.5)
    c.vline(31, 8, 23, ora[3])
    c.vline(32, 8, 23, yel[3])
    c.ellipse_ring(31.5, 15.5, 5.5, 5.5, yel[4], 32)
    c.px(31, 15, cre[6])
    c.px(32, 15, gls[5])
    c.px(31, 16, gls[5])
    c.px(32, 16, yel[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w04-dul-dmy", 2, 3, "formClass B", make_dul_dmy),
    ("wz-w04-dul-pod", 2, 2, "formClass B", make_dul_pod),
    ("wz-w04-dul-rck", 2, 2, "formClass B", make_dul_rck),
    ("wz-w04-dul-trp", 2, 3, "formClass B", make_dul_trp),
    ("wz-w04-dul-bnr", 2, 4, "formClass C", make_dul_bnr),
    ("wz-w04-dul-shd", 3, 2, "formClass B", make_dul_shd),
    ("wz-w04-dul-blc", 4, 2, "formClass B", make_dul_blc),
    ("wz-w04-dul-brz", 2, 2, "formClass B", make_dul_brz),
    ("wz-w04-dul-crst", 2, 2, "formClass B (hang)", make_dul_crst),
    ("wz-w04-dul-rng", 4, 2, "formClass B (decal)", make_dul_rng),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden")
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
    cell_w, cell_h = 320, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W04 Arcane Observatory, Duel & Vault - Batch w04_b02 Wizard Dueling Arena (4x QA | fable-city.json)",
        fill=(242, 238, 234, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(31, 28, 46, 255),
            outline=(70, 69, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 42, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 52, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(84, 76, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(84, 76, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(112, 106, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(42, 38, 64, 255), outline=(112, 106, 128, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(242, 238, 234, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(173, 179, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {rep.unique_colors} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("w04_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
