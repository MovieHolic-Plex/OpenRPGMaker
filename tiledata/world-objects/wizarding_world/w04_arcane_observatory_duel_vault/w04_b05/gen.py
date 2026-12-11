#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W04 batch w04_b05.

Slug: w04_arcane_observatory_duel_vault / Batch: w04_b05
Title: 고급 연금술·마법약 연구실 증류기·가마솥·결정재배기 (10)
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
# 1. wz-w04-alc-stl (3x3 = 48x48, formClass B)
# Complex brass-and-glass alchemical distillation rack bubbling luminous emerald and violet potions.
# ---------------------------------------------------------------------------
def make_alc_stl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    pnk = R["pink"]
    mapl = R["maple"]
    grn = R["green"]
    tea = R["teal"]
    cwh = R["coolwhite"]
    wht = R["white"]

    # 3/4 Dark-oak laboratory apparatus stand base (x=4..43, y=34..44)
    c.poly([(6, 34), (41, 34), (43, 39), (4, 39)], wod[4])
    c.hline(6, 41, 34, ced[5])
    c.hline(4, 43, 39, ced[4])
    c.rect(5, 40, 42, 43, dkw[2])
    c.rect(5, 43, 8, 44, wod[3])
    c.rect(39, 43, 42, 44, dkw[1])

    # Brass Retort Frame Uprights & Clamps (x=11, 24, 37; y=6..36)
    for rx in (11, 24, 37):
        c.vline(rx, 6, 36, yel[4] if rx < 30 else ora[3])
        c.hline(rx - 1, rx + 1, 36, ora[3])
    c.hline(11, 37, 8, yel[4])
    c.hline(11, 24, 21, ora[3])

    # Stage 1 (Left, x=7..16): Brass spirit burner heating a boiling Violet-Magenta Alembic Flask
    c.rect(9, 32, 13, 35, ora[3])
    c.hline(10, 12, 30, ora[4])  # Burner flame
    # Round glass boiling flask (cx=11, cy=24, r=4.8)
    c.ellipse(11, 24, 4.8, 4.8, gls[3])
    c.ellipse(11, 25.2, 3.8, 3.2, mapl[3])
    c.ellipse(10.5, 25.0, 2.8, 2.2, pnk[3])
    c.rect(10, 16, 12, 19, gls[4])
    # Swan-neck glass vapor tube arching over to center spiral condenser
    c.line(11, 16, 15, 11, cwh[4])
    c.hline(15, 22, 11, gls[5])

    # Stage 2 (Center, x=20..28, y=10..29): Glass Helical Spiral Condenser Tube
    c.rect(21, 11, 27, 27, gls[2])
    c.vline(21, 11, 27, cwh[4])
    # Spiral glowing emerald-cyan condensation coils inside glass jacket
    for sy in range(13, 26, 3):
        c.line(22, sy, 26, sy + 1, tea[4])
        c.px(23, sy, grn[4])
    # Drip spout feeding lower-right receiving flask
    c.line(24, 27, 32, 30, gls[5])

    # Stage 3 (Right): Upper violet reagent dropper funnel (y=9..18) + Lower Emerald Receiving Flask (y=28..37)
    c.poly([(34, 10), (40, 10), (38, 16), (36, 16)], gls[4])
    c.poly([(35, 12), (39, 12), (38, 15), (36, 15)], pnk[3])
    c.vline(37, 16, 22, gls[5])
    # Lower receiving Erlenmeyer/round flask brimming with luminous Emerald Elixir (cx=35, cy=32)
    c.ellipse(35, 32, 4.6, 4.2, gls[3])
    c.ellipse(35, 33, 3.8, 3.0, tea[3])
    c.ellipse(34.5, 33, 2.8, 2.2, grn[4])
    c.rect(34, 26, 36, 28, gls[5])

    c.shadow_under(5, 42, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline bubbling luminous potions, burner flame, and glass highlights!
    c.px_if_opaque(11, 30, yel[5])
    c.px_if_opaque(11, 29, wht[6])
    c.px_if_opaque(10, 24, pnk[5])
    c.px_if_opaque(12, 25, wht[6])
    c.px_if_opaque(8, 22, wht[6])
    c.px_if_opaque(23, 16, grn[5])
    c.px_if_opaque(24, 19, grn[5])
    c.px_if_opaque(34, 32, grn[5])
    c.px_if_opaque(35, 33, wht[6])
    c.px_if_opaque(37, 13, pnk[5])
    return c


# ---------------------------------------------------------------------------
# 2. wz-w04-alc-cld (2x2 = 32x32, formClass B)
# Heavy pewter wizard cauldron on clawed brass legs simmering glowing cyan elixir over embers.
# ---------------------------------------------------------------------------
def make_alc_cld() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    gls = R["glass"]
    tea = R["teal"]
    wht = R["white"]

    # Glowing hearth embers & ash bed beneath cauldron (cx=16, cy=27)
    c.ellipse(16, 27.5, 9.0, 2.2, kur[1])
    c.ellipse(16, 27.2, 6.5, 1.5, red[2])
    c.hline(13, 19, 27, ora[4])

    # Three Clawed Brass Lion-Paw Legs supporting cauldron (y=22..28)
    for lx, ly in ((8, 26), (15, 28), (23, 26)):
        c.rect(lx, ly - 3, lx + 1, ly, ora[3])
        c.px(lx, ly - 1, yel[4])

    # Heavy Wide-Bellied Pewter Cauldron Body (cx=16, cy=18, rx=10.5, ry=7.8)
    c.ellipse(16, 18.0, 10.5, 7.6, kur[1])
    c.ellipse(15.2, 17.5, 9.0, 6.6, kur[3])
    c.ellipse(13.5, 16.5, 5.5, 4.2, stl[3])
    # Twin brass ring handles on left & right sides
    c.ellipse_ring(5.5, 17.5, 1.8, 2.2, yel[4], 16)
    c.ellipse_ring(26.5, 17.5, 1.8, 2.2, ora[3], 16)

    # Thick Rolled Pewter Upper Lip & Simmering Cyan Elixir Mouth (cx=16, cy=11)
    c.ellipse(16, 11.2, 9.8, 3.6, stl[4])
    c.ellipse(16, 11.5, 8.2, 2.6, tea[3])
    c.ellipse(15.5, 11.5, 6.4, 1.9, gls[5])

    # Wooden stirring ladle resting on back-right rim + rising cyan vapor puffs (y=3..10)
    c.line(20, 11, 24, 6, R["cedar"][4])
    c.ellipse(14, 7, 2.0, 1.5, gls[4])
    c.ellipse(17, 4.5, 1.6, 1.4, tea[4])

    c.shadow_ellipse(16, 29, 10.0, 1.8, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline luminous cyan potion bubbles, vapor glow, and under-cauldron embers!
    c.px_if_opaque(14, 11, wht[6])
    c.px_if_opaque(16, 11, gls[6])
    c.px_if_opaque(18, 12, tea[5])
    c.px_if_opaque(14, 7, gls[6])
    c.px_if_opaque(17, 4, wht[6])
    c.px_if_opaque(16, 27, yel[5])
    c.px_if_opaque(10, 15, stl[5])
    return c


# ---------------------------------------------------------------------------
# 3. wz-w04-alc-cab (3x3 = 48x48, formClass B)
# Tall dark-oak apothecary shelving unit packed with glowing vials, dried roots, and specimen jars.
# ---------------------------------------------------------------------------
def make_alc_cab() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    red = R["red"]
    pnk = R["pink"]
    cre = R["cream"]

    # 3/4 Top Dark-Oak Cornice & Brass Mortar Crest (x=4..43, y=3..9)
    c.poly([(6, 4), (41, 4), (43, 8), (4, 8)], wod[4])
    c.hline(6, 41, 4, ced[5])
    c.hline(4, 43, 8, ced[4])
    c.rect(22, 2, 25, 5, yel[4])

    # Main Apothecary Cabinet Frame (x=5..42, y=9..44)
    c.rect(5, 9, 42, 44, wod[3])
    c.vline(5, 9, 44, ced[4])
    c.vline(42, 9, 44, dkw[1])
    # Dark interior backing & 3 shelves (x=8..39, y=10..33)
    c.rect(8, 10, 39, 33, dkw[0])
    for sy in (17, 25, 33):
        c.hline(7, 40, sy, ced[4])
        c.hline(7, 40, sy + 1, dkw[2])

    # Shelf 1 (y=11..16): Row of glowing colored potion vials!
    vials = [
        (9, red[3]), (13, gls[4]), (17, grn[3]), (21, pnk[3]),
        (26, ora[4]), (30, tea[4]), (34, R["blue"][3]), (37, red[4]),
    ]
    for vx, vcol in vials:
        c.rect(vx, 13, vx + 2, 16, vcol)
        c.px(vx + 1, 11, ced[5])  # Cork stopper
        c.px(vx + 1, 12, gls[5])

    # Shelf 2 (y=19..24): Large Specimen Jars (Dragon scales, golden feather, pickled mandrake)
    # Jar 1 (emerald dragon scales)
    c.rect(9, 20, 14, 24, gls[2])
    c.hline(9, 14, 19, ced[4])
    c.rect(10, 21, 13, 23, grn[3])
    # Jar 2 (floating golden phoenix feather)
    c.rect(17, 20, 22, 24, gls[2])
    c.hline(17, 22, 19, yel[4])
    c.line(18, 23, 21, 21, yel[4])
    # Jar 3 (glowing cyan mana jellyfish/spore)
    c.rect(25, 20, 30, 24, gls[3])
    c.hline(25, 30, 19, ced[4])
    c.rect(26, 21, 29, 23, tea[4])
    # Bundled dried roots on right
    c.rect(33, 21, 38, 24, R["earth"][3])
    c.hline(33, 38, 22, red[3])

    # Shelf 3 (y=27..32): Potion carboys, stacked herb tins & silver dragon-egg jar
    c.ellipse(12, 30, 3.0, 2.5, pnk[3])
    c.px(12, 27, ced[4])
    c.rect(18, 28, 23, 32, R["coolwhite"][4])
    c.rect(26, 29, 31, 32, wod[4])
    c.hline(27, 30, 30, cre[5])
    c.ellipse(36, 30, 2.5, 2.5, yel[4])

    # Lower 2x3 Bank of 6 Labeled Apothecary Herb Drawers (y=35..43)
    for dy in (35, 39):
        for dx in (8, 19, 30):
            c.rect(dx, dy, dx + 9, dy + 3, dkw[2])
            c.hline(dx, dx + 9, dy, wod[4])
            c.rect(dx + 3, dy + 1, dx + 6, dy + 2, cre[5])  # White apothecary label
            c.px(dx + 4, dy + 1, yel[4])
    c.rect(5, 44, 9, 45, wod[3])
    c.rect(38, 44, 42, 45, dkw[1])

    c.shadow_under(5, 42, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing potion vials & specimen jar gleams
    c.px_if_opaque(10, 14, red[5])
    c.px_if_opaque(14, 14, R["white"][6])
    c.px_if_opaque(18, 14, grn[5])
    c.px_if_opaque(22, 14, pnk[5])
    c.px_if_opaque(27, 22, R["white"][6])
    c.px_if_opaque(20, 21, yel[5])
    c.px_if_opaque(11, 29, pnk[5])
    c.px_if_opaque(35, 29, yel[5])
    return c


# ---------------------------------------------------------------------------
# 4. wz-w04-alc-tbl (4x2 = 64x32, formClass B)
# Stained stone-top alchemy workbench scattered with brass mortar, open grimoire, and smoking flasks.
# ---------------------------------------------------------------------------
def make_alc_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    stn = R["stone"]
    con = R["concrete"]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    red = R["red"]
    pnk = R["pink"]
    cre = R["cream"]

    # 3/4 Heavy Stone-Slab Alchemy Workbench Top (x=3..60, y=6..16)
    c.poly([(6, 6), (57, 6), (60, 15), (3, 15)], con[3])
    c.hline(6, 57, 6, con[5])
    c.hline(3, 60, 15, con[4])
    c.hline(4, 59, 16, stn[1])
    # Subtle spilled alchemical potion stain on right stone slab
    c.ellipse(42, 12, 4.5, 1.8, tea[2])

    # Sturdy Dark-Timber Frame, 3 Reagent Drawers & Lower Stretcher Shelf (y=17..28)
    c.rect(5, 17, 58, 22, wod[3])
    for dx0 in (9, 26, 43):
        c.rect(dx0, 18, dx0 + 11, 21, dkw[2])
        c.hline(dx0 + 4, dx0 + 7, 19, yel[4])
    for lx in (5, 55):
        c.rect(lx, 17, lx + 3, 28, wod[3])
        c.vline(lx, 17, 28, ced[4] if lx < 30 else wod[2])
    c.rect(9, 25, 54, 26, dkw[2])
    c.hline(9, 54, 25, wod[3])

    # Workbench Props on 3/4 Stone Top:
    # 1) Brass Mortar & Pestle with crushed emerald herbs on left (x=9..15, y=8..13)
    c.poly([(9, 10), (15, 10), (14, 13), (10, 13)], yel[4])
    c.hline(10, 14, 10, grn[4])
    c.line(13, 10, 15, 7, yel[5])

    # 2) Open Leather-Bound Potion Recipe Grimoire in center-left (x=19..31, y=8..14)
    c.rect(19, 9, 31, 14, R["maple"][2])
    c.rect(20, 9, 30, 13, cre[5])
    c.vline(25, 9, 13, wod[2])
    c.hline(21, 24, 11, dkw[2])
    c.rect(27, 10, 29, 12, tea[3])  # Alchemical diagram on right page

    # 3) Wooden Test-Tube Rack & Smoking Erlenmeyer Flasks on right (x=35..54, y=3..14)
    c.rect(35, 9, 43, 13, wod[3])
    for tx, tcol in ((36, red[4]), (38, gls[5]), (40, yel[4]), (42, grn[4])):
        c.vline(tx, 7, 12, tcol)
    # Conical smoking cyan flask + round ruby retort on far right
    c.poly([(48, 8), (50, 8), (52, 13), (46, 13)], gls[4])
    c.hline(47, 51, 12, tea[4])
    c.ellipse(49, 5, 1.8, 1.2, gls[5])  # Rising alchemical vapor puff
    c.px(50, 3, cwh_col := R["coolwhite"][5])
    c.ellipse(55, 11, 2.2, 2.2, pnk[3])
    c.px(55, 8, ced[4])

    c.shadow_under(5, 58, 29, 30, stn[1])
    c.outline_silhouette(ink)

    # Post-outline glowing flasks, vapor gleam & brass mortar glint
    c.px_if_opaque(11, 11, R["white"][6])
    c.px_if_opaque(49, 11, R["white"][6])
    c.px_if_opaque(49, 5, gls[6])
    c.px_if_opaque(55, 10, pnk[5])
    return c


# ---------------------------------------------------------------------------
# 5. wz-w04-alc-cry (2x2 = 32x32, formClass B)
# Brass-rimmed glass bell jar pedestal nurturing glowing cyan and magenta mana crystals.
# ---------------------------------------------------------------------------
def make_alc_cry() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    pnk = R["pink"]
    red = R["red"]
    cwh = R["coolwhite"]
    wht = R["white"]

    # 3/4 Octagonal Mahogany & Brass Arcane Incubator Pedestal (cx=16, y=20..28)
    c.ellipse(16, 27, 9.5, 2.6, dkw[2])
    c.rect(8, 22, 23, 27, wod[3])
    c.ellipse(16, 22, 9.5, 3.0, ora[3])
    c.ellipse(16, 21.5, 8.5, 2.5, yel[4])
    # Brass rune vent slots on front of pedestal
    for vx in (11, 16, 20):
        c.px(vx, 25, tea[4])

    # Glass Bell Jar Dome Body (x=8..23, y=5..21)
    c.rect(9, 10, 22, 21, gls[1])
    c.ellipse(15.5, 10, 6.5, 5.2, gls[1])
    # Glass dome outer rim highlights & top brass finial knob
    c.vline(9, 10, 20, gls[4])
    c.vline(10, 9, 20, cwh[4])
    c.vline(22, 10, 20, gls[3])
    c.rect(15, 3, 16, 4, yel[4])

    # Cluster of Growing Cyan & Magenta Mana Crystal Spires inside Bell Jar!
    # Tall center-left Cyan spire (x=12..15, y=8..21)
    c.poly([(14, 8), (16, 13), (15, 21), (12, 21), (12, 13)], tea[3])
    c.poly([(14, 8), (14, 21), (12, 21), (12, 13)], gls[5])
    # Angled right Magenta-Rose spire (x=16..20, y=10..21)
    c.poly([(19, 10), (20, 14), (19, 21), (16, 21), (17, 14)], red[3])
    c.poly([(19, 10), (18, 21), (16, 21), (17, 14)], pnk[4])
    # Small left secondary cyan crystal shard
    c.poly([(10, 15), (12, 17), (12, 21), (10, 21)], gls[4])

    c.shadow_ellipse(16, 29, 10.0, 1.8, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline radiant mana crystal cores & glass dome specular
    c.px_if_opaque(13, 10, wht[6])
    c.px_if_opaque(13, 14, gls[6])
    c.px_if_opaque(18, 12, pnk[5])
    c.px_if_opaque(18, 15, wht[6])
    c.px_if_opaque(11, 8, wht[6])
    c.px_if_opaque(16, 25, gls[6])
    return c


# ---------------------------------------------------------------------------
# 6. wz-w04-alc-frn (3x3 = 48x48, formClass B)
# Domed gothic brick alchemical crucible furnace radiating molten golden-orange heat.
# ---------------------------------------------------------------------------
def make_alc_frn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    stn = R["stone"]
    brk = R["brick"]
    rtf = R["rooftile"]
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    wht = R["white"]

    # Stepped octagonal flagstone hearth base (x=7..40, y=38..44)
    c.ellipse(24, 42, 16.5, 3.2, stn[2])
    c.rect(9, 38, 38, 42, stn[3])
    c.hline(9, 38, 38, stn[5])

    # Cylindrical/Domed Gothic Brick Athanor Furnace Body (x=10..37, y=13..38)
    c.rect(11, 21, 36, 38, brk[2])
    c.rect(11, 21, 22, 38, brk[3])
    c.ellipse(23.5, 21, 12.8, 8.5, brk[2])
    c.ellipse(22.5, 20.5, 10.5, 7.2, brk[4])
    # Brick mortar courses & sunlit terracotta bricks
    for by in range(18, 37, 4):
        c.hline(12, 35, by, brk[1])
        for bx in range(13 + (by % 3), 34, 6):
            c.px(bx, by + 1, brk[5] if bx < 24 else brk[2])

    # Riveted Wrought-Iron Binding Hoops & Brass Damper Wheel on right (x=37..40)
    for hy in (22, 34):
        c.hline(11, 36, hy, kur[2])
        c.hline(11, 22, hy, stl[3])
    c.ellipse_ring(38, 28, 2.0, 2.8, yel[3], 16)
    c.hline(36, 38, 28, kur[2])

    # Iron Chimney Flue Pipe & Brass Collar rising from dome apex (x=21..26, y=3..14)
    c.rect(21, 5, 26, 14, kur[2])
    c.vline(21, 5, 14, stl[3])
    c.hline(20, 27, 5, yel[4])
    c.hline(20, 27, 12, ora[3])

    # Arched Wrought-Iron Firebox Doorway revealing Glowing Crucible inside (x=17..30, y=25..37)
    c.rect(17, 26, 30, 37, kur[1])
    c.hline(19, 28, 25, stl[3])
    c.rect(19, 27, 28, 36, red[2])
    c.ellipse(23.5, 32, 4.0, 3.5, ora[4])
    # Stone/clay smelting crucible sitting centered in roaring furnace heart (x=21..26, y=31..35)
    c.poly([(21, 31), (26, 31), (25, 35), (22, 35)], kur[2])
    c.hline(22, 25, 31, yel[5])

    c.shadow_ellipse(24, 44, 17.0, 2.2, stn[1])
    c.outline_silhouette(ink)

    # Post-outline white-hot molten Philosopher's gold in crucible & chimney sparks!
    c.px_if_opaque(23, 31, wht[6])
    c.px_if_opaque(24, 31, yel[5])
    c.px_if_opaque(23, 29, yel[5])
    c.px_if_opaque(24, 28, wht[6])
    c.px_if_opaque(21, 30, ora[5])
    c.px_if_opaque(26, 30, yel[4])
    c.px_if_opaque(23, 4, ora[5])
    return c


# ---------------------------------------------------------------------------
# 7. wz-w04-alc-rck (2x3 = 32x48, formClass B)
# Timber apothecary rack hung with bundled luminous herbs, silver leaves, and potion pouches.
# ---------------------------------------------------------------------------
def make_alc_rck() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    fol = R["foliage"]
    mos = R["moss"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    red = R["red"]
    yel = R["yellow"]
    cha = R["cha"]

    # Tall 3/4 Dark-Timber Apothecary Drying Frame (x=4..27, y=4..44)
    c.rect(5, 5, 7, 44, wod[3])
    c.vline(5, 5, 44, ced[4])
    c.rect(24, 5, 26, 44, dkw[2])
    c.poly([(5, 4), (26, 4), (27, 7), (4, 7)], wod[4])
    c.hline(5, 26, 4, ced[5])

    # Row 1 Iron Hook Rail (y=9) + Hanging Luminous Herb & Silver-Leaf Bundles (y=10..19)
    c.hline(7, 24, 9, kur[3])
    # Emerald sage bundle, Silver moonleaf bundle, Crimson dragon-wort, Cyan glow-herb
    bundles_1 = [
        (9, fol[3], fol[5]),
        (13, cwh[3], cwh[5]),
        (17, mos[3], yel[4]),
        (21, R["teal"][3], gls[5]),
    ]
    for bx, b_mid, b_hi in bundles_1:
        c.px(bx, 10, yel[4])  # Twine tie
        c.poly([(bx - 1, 11), (bx + 1, 11), (bx + 2, 17), (bx - 1, 18)], b_mid)
        c.vline(bx, 12, 16, b_hi)

    # Row 2 Iron Hook Rail (y=21) + Hanging Mandrake Roots & Dried Lavender/Mushrooms (y=22..31)
    c.hline(7, 24, 21, kur[3])
    bundles_2 = [
        (10, R["earth"][2], fol[4]),
        (15, R["pink"][2], R["pink"][4]),
        (20, cwh[3], gls[5]),
    ]
    for bx, b_mid, b_hi in bundles_2:
        c.px(bx, 22, red[3])
        c.rect(bx - 1, 23, bx + 1, 29, b_mid)
        c.px(bx, 25, b_hi)
        c.px(bx - 1, 30, b_mid)
        c.px(bx + 1, 30, b_mid)

    # Lower 3/4 Slatted Timber Shelf holding Tied Leather & Velvet Reagent Pouches (y=34..42)
    c.poly([(6, 34), (25, 34), (26, 37), (5, 37)], wod[4])
    c.hline(5, 26, 37, ced[4])
    for px0, p_col in ((8, red[2]), (14, cha[4]), (20, R["navy"][2])):
        c.ellipse(px0 + 1.5, 35, 2.2, 2.0, p_col)
        c.hline(px0 + 1, px0 + 2, 33, yel[4])
    c.hline(7, 24, 42, wod[2])

    c.shadow_under(5, 26, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline luminous silver-leaf & cyan moon-herb sparkles
    c.px_if_opaque(13, 14, R["white"][6])
    c.px_if_opaque(21, 15, gls[6])
    c.px_if_opaque(20, 26, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 8. wz-w04-alc-crt (2x2 = 32x32, formClass B)
# Two-tier brass-and-oak rolling lab trolley carrying neatly racked red, blue, and emerald potions.
# ---------------------------------------------------------------------------
def make_alc_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    blu = R["blue"]
    grn = R["green"]
    tea = R["teal"]
    gls = R["glass"]

    # Four brass-and-iron swivel caster wheels at bottom (y=26..29)
    for wx in (7, 23):
        c.rect(wx, 26, wx + 2, 28, R["kuro"][2])
        c.px(wx + 1, 27, yel[4])

    # Brass upright corner posts & arched left push handle (x=4..26, y=8..26)
    c.vline(6, 9, 25, yel[4])
    c.vline(25, 9, 25, ora[3])
    c.hline(4, 6, 9, yel[4])
    c.vline(4, 9, 13, yel[4])

    # Lower 3/4 Oak Tray & Brass Guard Rail + Racked Potion Carboys (y=19..25)
    c.poly([(7, 21), (24, 21), (26, 25), (5, 25)], wod[4])
    c.hline(5, 26, 25, ced[4])
    for px0, pcol in ((9, blu[3]), (14, red[3]), (19, tea[3])):
        c.rect(px0, 19, px0 + 3, 23, pcol)
        c.px(px0 + 1, 18, ced[5])
    c.hline(6, 25, 20, yel[3])  # Lower brass retaining rail

    # Upper 3/4 Oak Tray & Brass Guard Rail + Racked Vibrant Potions (y=6..15)
    c.poly([(7, 11), (24, 11), (26, 15), (5, 15)], wod[4])
    c.hline(5, 26, 15, ced[5])
    for px0, pcol in ((8, red[3]), (12, grn[3]), (16, gls[4]), (20, ora[4])):
        c.rect(px0, 8, px0 + 2, 13, pcol)
        c.px(px0 + 1, 6, ced[5])
        c.px(px0 + 1, 7, gls[5])
    c.hline(6, 25, 10, yel[4])  # Upper brass retaining rail

    c.shadow_under(5, 26, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline gleaming potion highlights
    c.px_if_opaque(9, 9, red[5])
    c.px_if_opaque(13, 9, grn[5])
    c.px_if_opaque(17, 9, R["white"][6])
    c.px_if_opaque(21, 9, yel[5])
    c.px_if_opaque(10, 21, blu[5])
    return c


# ---------------------------------------------------------------------------
# 9. wz-w04-alc-bks (2x2 = 32x32, formClass B)
# Carved stone lectern holding a massive iron-clasped ancient alchemy tome radiating faint glow.
# ---------------------------------------------------------------------------
def make_alc_bks() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    stn = R["stone"]
    con = R["concrete"]
    kur = R["kuro"]
    stl = R["steel"]
    mapl = R["maple"]
    cre = R["cream"]
    yel = R["yellow"]
    gls = R["glass"]
    tea = R["teal"]
    wht = R["white"]

    # Stepped Carved Gothic Limestone Pedestal Base & Fluted Pillar (x=8..23, y=15..29)
    c.rect(8, 26, 23, 28, stn[2])
    c.hline(8, 23, 26, con[4])
    c.rect(11, 16, 20, 25, con[3])
    c.rect(11, 16, 15, 25, con[4])
    c.vline(11, 16, 25, con[5])
    # Gothic pointed niche carved on stone pillar front
    c.rect(14, 19, 17, 24, stn[2])

    # 3/4 Slanted Stone Lectern Cradle (x=5..26, y=8..16)
    c.poly([(7, 8), (24, 8), (26, 15), (5, 15)], con[4])
    c.hline(5, 26, 15, con[5])
    c.hline(6, 25, 16, stn[2])

    # Massive Iron-Clasped Forbidden Alchemy Grimoire Chained Shut on Lectern (x=7..24, y=5..14)
    c.poly([(8, 5), (23, 5), (24, 13), (7, 13)], mapl[1])
    c.poly([(8, 5), (15, 5), (15, 13), (7, 13)], mapl[2])
    # Thick parchment page block visible along bottom & right edge
    c.hline(8, 23, 14, cre[4])
    # Iron corner bosses & diagonal wrought-iron binding chains + heavy brass padlock!
    for cx_b, cy_b in ((8, 5), (23, 5), (7, 13), (24, 13)):
        c.px(cx_b, cy_b, stl[4])
    c.line(8, 6, 23, 12, stl[4])
    c.line(23, 6, 8, 12, kur[3])
    # Heavy brass rune-padlock hanging over front center clasp (x=14..17, y=12..16)
    c.rect(14, 13, 17, 16, yel[4])
    c.px(15, 12, stl[5])

    c.shadow_under(8, 23, 29, 30, stn[1])
    c.outline_silhouette(ink)

    # Post-outline eerie cyan-gold arcane glow seeping from chained grimoire seam & rune lock!
    c.px_if_opaque(15, 9, wht[6])
    c.px_if_opaque(16, 9, gls[6])
    c.px_if_opaque(11, 14, gls[6])
    c.px_if_opaque(19, 14, tea[5])
    c.px_if_opaque(15, 14, yel[5])
    return c


# ---------------------------------------------------------------------------
# 10. wz-w04-alc-cir (3x3 = 48x48, formClass B, decal=true)
# Flat glowing golden-and-cyan geometric transmutation circle inscribed on stone lab floor.
# ---------------------------------------------------------------------------
def make_alc_cir() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    asp = R["asphalt"]
    pav = R["pavement"]
    kur = R["kuro"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    gls = R["glass"]
    tea = R["teal"]

    cx, cy = 23.5, 23.5
    # Flat stone laboratory floor disc surface (r=20.5) — pure walkable floor decal
    c.ellipse(cx, cy, 20.8, 20.8, kur[1])
    c.ellipse(cx, cy, 19.8, 19.8, asp[1])
    # Subtle stone slab joints under chalk lines
    c.hline(5, 42, 23, asp[0])
    c.vline(23, 5, 42, asp[0])

    # Outer Double Chalked Golden Transmutation Rings (r=18.5 & r=15.5)
    c.ellipse_ring(cx, cy, 18.5, 18.5, ora[3], 96)
    c.ellipse_ring(cx, cy, 15.5, 15.5, yel[4], 84)
    # Arcane rune dots along outer ring track
    for i in range(16):
        ang = 2.0 * math.pi * (i + 0.5) / 16.0
        rx = int(round(cx + 17.0 * math.cos(ang)))
        ry = int(round(cy + 17.0 * math.sin(ang)))
        c.px(rx, ry, gls[5] if i % 4 == 0 else yel[4])

    # Interlocking Hexagram (Two Equilateral Triangles: Gold Upward + Cyan Downward, r=15)
    tri_up: list[tuple[int, int]] = []
    tri_dn: list[tuple[int, int]] = []
    for k in range(3):
        a_up = -0.5 * math.pi + 2.0 * math.pi * k / 3.0
        a_dn = 0.5 * math.pi + 2.0 * math.pi * k / 3.0
        tri_up.append((int(round(cx + 14.8 * math.cos(a_up))), int(round(cy + 14.8 * math.sin(a_up)))))
        tri_dn.append((int(round(cx + 14.8 * math.cos(a_dn))), int(round(cy + 14.8 * math.sin(a_dn)))))

    for k in range(3):
        c.line(tri_up[k][0], tri_up[k][1], tri_up[(k + 1) % 3][0], tri_up[(k + 1) % 3][1], tea[4])
        c.line(tri_dn[k][0], tri_dn[k][1], tri_dn[(k + 1) % 3][0], tri_dn[(k + 1) % 3][1], yel[4])

    # Inner Philosopher's Stone Square & Circle Glyph (r=7.5)
    c.frame(18, 18, 29, 29, ora[4])
    c.ellipse_ring(cx, cy, 5.2, 5.2, gls[5], 40)
    c.rect(23, 23, 24, 24, cre[6])
    c.px(23, 23, gls[6])
    c.px(24, 24, yel[5])

    # Four Cardinal Glowing Elemental Nodes at N, S, E, W
    for nx, ny in ((23, 8), (23, 39), (8, 23), (39, 23)):
        c.rect(nx, ny, nx + 1, ny + 1, tea[4])
        c.px(nx, ny, gls[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w04-alc-stl", 3, 3, "formClass B", make_alc_stl),
    ("wz-w04-alc-cld", 2, 2, "formClass B", make_alc_cld),
    ("wz-w04-alc-cab", 3, 3, "formClass B", make_alc_cab),
    ("wz-w04-alc-tbl", 4, 2, "formClass B", make_alc_tbl),
    ("wz-w04-alc-cry", 2, 2, "formClass B", make_alc_cry),
    ("wz-w04-alc-frn", 3, 3, "formClass B", make_alc_frn),
    ("wz-w04-alc-rck", 2, 3, "formClass B", make_alc_rck),
    ("wz-w04-alc-crt", 2, 2, "formClass B", make_alc_crt),
    ("wz-w04-alc-bks", 2, 2, "formClass B", make_alc_bks),
    ("wz-w04-alc-cir", 3, 3, "formClass B (decal)", make_alc_cir),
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
        "W04 Arcane Observatory, Duel & Vault - Batch w04_b05 Alchemy & Potions Lab (4x QA | fable-city.json)",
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

    verify_against_catalog("w04_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
