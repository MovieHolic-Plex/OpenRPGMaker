#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W01 batch w01_b03.

Slug: w01_academy_classrooms_library / Batch: w01_b03
Title: 변신술·어둠방어술·마법학 교실 가구 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked RGBA, pv=0, av=0, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight; Class C flat decal)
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

    def ring(self, cx: float, cy: float, r_in: float, r_out: float, col: RGBA) -> None:
        x_min = max(0, int(cx - r_out - 2))
        x_max = min(self.w - 1, int(cx + r_out + 2))
        y_min = max(0, int(cy - r_out - 2))
        y_max = min(self.h - 1, int(cy + r_out + 2))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                d = math.hypot(x - cx, y - cy)
                if r_in <= d <= r_out:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w01-cls-chalkboard (4x3 = 64x48, Class A)
# Tall dark slate blackboard in a gothic oak frame chalked with rune diagrams
# and wand movement arcs.
# ---------------------------------------------------------------------------
def make_cls_chalkboard() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    asp = R["asphalt"]
    whi = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    yel = R["yellow"]
    gls = R["glass"]
    pnk = R["pink"]
    til = R["tile"]

    # Ground contact shadow (bottom-right offset under trestle feet & shelf)
    c.rect(4, 44, 13, 46, asp[0])
    c.rect(52, 44, 61, 46, asp[0])
    c.rect(12, 43, 53, 45, asp[0])

    # --- Protruding 3/4 Carved Oak Trestle Sleigh-Feet (left x=3..11, right x=52..60) ---
    for fx0, fx1 in ((3, 11), (52, 60)):
        c.rect(fx0, 37, fx1, 44, dkw[0])
        c.px(fx0, 37, None)
        c.px(fx1, 37, None)
        # 3/4 flat top deck of sleigh foot (y=38..41 -> 4px deep top surface)
        c.rect(fx0 + 1, 38, fx1 - 1, 40, wod[5])
        c.hline(fx0 + 1, fx1 - 1, 39, ced[4])
        c.hline(fx0 + 1, fx1 - 1, 41, ced[5])  # sunlit front bevel
        # Front vertical block face (y=42..43)
        c.rect(fx0 + 1, 42, fx1 - 1, 43, wod[3])
        c.hline(fx0 + 1, fx1 - 1, 43, wod[1])
        c.px((fx0 + fx1) // 2, 42, yel[4])     # brass mortise pin

    # --- Lower Stretcher Supply Shelf between uprights (x=9..54, y=37..42) ---
    c.rect(9, 37, 54, 42, dkw[0])
    c.rect(10, 38, 53, 40, wod[4])             # 3px 3/4 shelf top plane
    c.hline(10, 53, 39, wod[3])                # plank seam
    c.hline(10, 53, 40, ced[4])                # front shelf lip
    c.hline(10, 53, 41, wod[2])                # front apron

    # Spare wooden chalk box & folded cleaning cloth on lower shelf
    c.rect(15, 35, 23, 39, dkw[1])
    c.rect(16, 36, 22, 38, ced[4])
    for cx_s, col_s in ((17, whi[6]), (18, yel[5]), (20, cwh[5]), (21, pnk[4])):
        c.px(cx_s, 36, col_s)
    # Folded blue-grey slate duster cloth
    c.rect(40, 36, 47, 39, til[1])
    c.rect(41, 36, 46, 38, til[4])
    c.hline(41, 45, 37, til[5])

    # --- Vertical Turned Gothic Oak Uprights (left x=5..9, right x=54..58) ---
    for px0, is_left in ((5, True), (54, False)):
        c.rect(px0, 4, px0 + 4, 41, dkw[0])
        c.vline(px0 + 1, 5, 40, ced[4] if is_left else ced[3])
        c.vline(px0 + 2, 5, 40, wod[4] if is_left else wod[3])
        c.vline(px0 + 3, 5, 40, wod[2] if is_left else wod[1])
        # Gothic spire finials at top (y=1..4)
        cx_p = px0 + 2
        c.px(cx_p, 1, dkw[1])
        c.hline(cx_p - 1, cx_p + 1, 2, ced[5])
        c.hline(px0 + 1, px0 + 3, 3, yel[4])  # brass finial collar
        # Brass revolving-frame pivot trunnions at mid-height (y=21..23)
        bx0 = px0 - 1 if is_left else px0 + 1
        c.rect(bx0, 21, bx0 + 4, 23, dkw[1])
        c.rect(bx0 + 1, 21, bx0 + 3, 22, yel[4])
        c.px(bx0 + 1, 21, yel[5])

    # --- Ornate Gothic Oak Top Cornice Hood (x=4..59, y=4..12) ---
    # Center gothic gable crest & brass school shield (x=26..37, y=1..5)
    c.hline(30, 33, 1, dkw[0])
    c.rect(28, 2, 35, 4, dkw[0])
    c.rect(29, 2, 34, 4, wod[4])
    c.rect(30, 2, 33, 4, yel[4])
    c.px(31, 2, yel[5])
    c.px(32, 3, yel[2])

    # 3/4 Top Plane of Oak Cornice (y=4..9 -> 6px deep visible sunlit top!)
    c.rect(5, 4, 58, 11, dkw[0])
    c.rect(6, 5, 57, 8, wod[5])
    c.hline(6, 57, 5, wod[4])
    c.hline(6, 57, 7, ced[4])
    c.hline(5, 58, 9, ced[5])   # crisp sunlit front cornice lip
    c.hline(6, 57, 10, wod[3])  # carved gothic frieze
    for gx in range(11, 53, 4):
        c.px(gx, 10, dkw[1])
        c.px(gx + 1, 10, ced[4])
    c.hline(9, 54, 12, dkw[0])  # cornice overhang shadow onto slate

    # --- Dark Slate Blackboard (x=9..54, y=12..32) ---
    c.frame(9, 12, 54, 32, wod[2])
    c.rect(10, 13, 53, 31, kur[1])
    # Subtle wiped-chalk slate dust clouds for authentic classroom texture
    for sx0, sy0, sw, sh in [(12, 15, 13, 12), (31, 16, 18, 11), (22, 23, 8, 5)]:
        c.rect(sx0, sy0, sx0 + sw, sy0 + sh, kur[2])
    for dx, dy in [(15, 14), (24, 28), (34, 15), (46, 27), (49, 19)]:
        c.px(dx, dy, asp[2])

    # Left Diagram: Crisp Transfiguration Arcane Circle, Inscribed Triangle & Runes
    c.ring(18.5, 20.5, 5.2, 6.3, cwh[4])
    c.line(18, 15, 14, 24, whi[6])
    c.line(19, 15, 23, 24, whi[5])
    c.hline(14, 23, 24, whi[6])
    c.px(18, 20, yel[5])
    c.px(19, 20, yel[4])
    # Cardinal rune ticks & chalk formula below circle
    for rx_t, ry_t in [(18, 13), (12, 20), (25, 20), (18, 27)]:
        c.px(rx_t, ry_t, whi[6])
    for fx in (13, 14, 16, 18, 19, 21, 23, 24):
        c.px(fx, 29, cwh[4])
    c.px(17, 29, pnk[4])

    # Dotted chalk center divider
    for dy in range(15, 30, 2):
        c.px(28, dy, kur[4])

    # Right Diagram: Wand Movement Trajectory ("Swish and Flick!") & Arcane Glyphs
    arc_pts = [
        (31, 26), (32, 23), (33, 20), (35, 17), (37, 16), (39, 18),
        (40, 21), (42, 23), (44, 22), (46, 19), (48, 16), (50, 15),
    ]
    for i in range(len(arc_pts) - 1):
        x0, y0 = arc_pts[i]
        x1, y1 = arc_pts[i + 1]
        c.line(x0, y0, x1, y1, cre[6] if i < 7 else yel[5])
    # Crisp wand-tip arrowhead & cyan sparkle at (50, 15)
    c.px(50, 15, whi[6])
    c.px(48, 15, yel[5])
    c.px(49, 15, whi[6])
    c.px(50, 17, yel[5])
    c.px(51, 14, gls[6])
    # Secondary dotted motion guide arc
    for gx, gy in [(33, 27), (36, 25), (39, 26), (43, 27), (47, 24), (49, 21)]:
        c.px(gx, gy, gls[5])
    # 3 crisp rune annotations
    # Rune A (top-left of arc)
    for rx_a, ry_a in [(31, 15), (31, 16), (31, 17), (32, 15), (33, 16)]:
        c.px(rx_a, ry_a, whi[6])
    # Rune B (upper-center)
    for rx_b, ry_b in [(42, 15), (43, 14), (44, 15), (43, 16), (43, 17)]:
        c.px(rx_b, ry_b, cwh[5])
    # Rune C (bottom-right) + pink underline
    for rx_c, ry_c in [(45, 27), (46, 26), (47, 27), (46, 28), (49, 26), (49, 28), (50, 27)]:
        c.px(rx_c, ry_c, whi[6])
    c.hline(31, 38, 29, pnk[4])
    c.hline(41, 50, 29, cwh[4])

    # --- Projecting 3/4 Chalk Tray Ledge (x=8..55, y=32..35) ---
    c.rect(8, 32, 55, 35, dkw[0])
    c.hline(9, 54, 32, wod[3])
    c.hline(9, 54, 33, ced[4])  # visible 3/4 tray trough
    c.hline(9, 54, 34, ced[5])  # bright sunlit front rail lip
    # Chalk sticks & wooden felt eraser sitting on tray
    c.hline(14, 16, 32, whi[6])
    c.hline(19, 20, 33, yel[5])
    c.hline(27, 29, 32, whi[6])
    c.hline(34, 35, 33, gls[5])
    # Wooden felt block eraser (x=43..48, y=31..33)
    c.rect(43, 31, 48, 33, dkw[1])
    c.hline(44, 47, 31, ced[5])
    c.hline(44, 47, 32, cwh[5])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w01-cls-prof-desk (3x2 = 48x32, Class A)
# Heavy oak professor desk topped with stacked leather tomes, miniature globe,
# brass candleholder, and quill inkwell.
# ---------------------------------------------------------------------------
def make_cls_prof_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    aka = R["aka"]
    nav = R["navy"]
    blu = R["blue"]
    fol = R["foliage"]
    strw = R["straw"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow (with gothic arch recesses matching plinth feet)
    c.rect(4, 28, 45, 30, asp[0])

    # --- Heavy Carved Gothic Oak Desk Body (x=2..45, y=6..28) ---
    c.rect(2, 6, 45, 27, dkw[0])
    # Carve two arched floor gaps at y=27..28 between the 3 carved plinth blocks
    for gx0, gx1 in ((14, 18), (29, 33)):
        c.rect(gx0, 27, gx1, 27, asp[0])
    for px0, px1 in ((3, 13), (19, 28), (34, 44)):
        c.hline(px0, px1, 28, dkw[0])
        c.hline(px0 + 1, px1 - 1, 27, ced[3])

    # 1) 3/4 Oak Desktop Plane (y=6..15 -> 10px deep visible top surface = 43%!)
    c.hline(3, 44, 6, dkw[1])
    c.rect(3, 7, 44, 14, wod[4])
    c.hline(3, 44, 7, wod[5])
    c.hline(4, 43, 10, ced[4])
    c.hline(4, 43, 13, wod[5])
    c.vline(3, 7, 14, ced[4])
    c.vline(44, 7, 14, wod[2])

    # Inset crimson velvet & gold-cornered desk blotter (x=16..31, y=8..13)
    c.rect(16, 8, 31, 13, aka[0])
    c.rect(17, 9, 30, 12, aka[3])
    for bx, by in [(17, 9), (30, 9), (17, 12), (30, 12)]:
        c.px(bx, by, yel[4])

    # Overhanging molded bullnose desktop edge (y=15..16)
    c.hline(2, 45, 15, ced[5])
    c.px(2, 15, dkw[0])
    c.px(45, 15, dkw[0])
    c.hline(3, 44, 16, dkw[0])

    # 2) Gothic Carved Front Facade (y=17..26)
    c.rect(3, 17, 44, 26, wod[3])
    # 4 vertical fluted gothic pilasters
    for vx in (3, 14, 31, 42):
        c.vline(vx, 17, 26, ced[4])
        c.vline(vx + 1, 17, 26, wod[4])
        c.vline(vx + 2, 17, 26, dkw[1])

    # Left & Right recessed gothic lancet panels (x=6..13 and x=34..41)
    for lx0 in (6, 34):
        c.rect(lx0, 18, lx0 + 7, 25, dkw[1])
        c.rect(lx0 + 1, 19, lx0 + 6, 25, wod[2])
        c.hline(lx0 + 2, lx0 + 5, 18, wod[2])  # pointed arch crown
        c.vline(lx0 + 6, 19, 25, ced[3])
        c.hline(lx0 + 1, lx0 + 6, 25, ced[3])
        # Brass shield escutcheon
        c.rect(lx0 + 3, 21, lx0 + 4, 22, yel[4])

    # Center double-arch crest panel (x=17..30, y=18..25)
    c.rect(17, 18, 30, 25, dkw[1])
    for ax0 in (18, 24):
        c.rect(ax0, 19, ax0 + 5, 25, wod[2])
        c.hline(ax0 + 1, ax0 + 4, 18, wod[2])
        c.hline(ax0, ax0 + 5, 25, ced[3])
    # Central gilded academy crest medallion
    c.rect(23, 20, 24, 23, yel[4])
    c.px(23, 20, yel[5])

    # --- 3) Rich Desktop Props (overlapping top edge y=1..14) ---
    # A. Left (x=5..14, y=3..13): Stacked Leather Spell Tomes
    # Lower thick crimson tome
    c.rect(5, 8, 14, 13, aka[0])
    c.rect(6, 9, 13, 11, aka[3])
    c.hline(6, 13, 9, aka[4])
    c.hline(6, 13, 12, cre[5])   # thick cream page block
    c.px(7, 12, yel[4])          # brass clasp
    c.px(12, 12, yel[4])
    # Upper angled royal-navy grimoire
    c.rect(6, 4, 13, 9, nav[0])
    c.rect(7, 5, 12, 7, nav[3])
    c.hline(7, 12, 5, nav[4])
    c.px(9, 6, yel[5])           # gold cover rune emblem
    c.px(10, 6, yel[4])
    c.hline(7, 12, 8, cre[6])    # upper book pages

    # B. Back-Center-Left (x=17..20, y=1..9): Brass Candlestick & Glowing Flame
    c.rect(17, 7, 20, 9, yel[1])
    c.hline(17, 20, 8, yel[4])
    c.rect(18, 4, 19, 7, cre[6])
    c.px(19, 5, cre[4])
    c.px(18, 2, yel[5])
    c.px(18, 3, yel[5])
    c.px(19, 3, org[4])
    c.px(18, 1, cre[6])

    # C. Center Blotter (x=20..28, y=9..13): Unrolled Lecture Parchment & Red Wax Seal
    c.rect(20, 9, 28, 13, cre[5])
    c.hline(20, 28, 9, cre[6])
    c.vline(28, 9, 13, cre[3])
    for wx in (21, 22, 24, 25):
        c.px(wx, 10, wod[2])
        c.px(wx + 1, 11, wod[2])
    c.px(26, 12, red[4])  # crimson wax seal

    # D. Right-Center (x=30..35, y=3..12): Glass Inkwell & White Feather Quill
    c.rect(30, 9, 32, 12, gls[0])
    c.px(31, 9, yel[4])   # brass inkpot collar
    c.px(31, 10, gls[5])  # glass highlight
    c.px(31, 11, gls[2])
    # Diagonal white swan-feather quill
    c.line(31, 8, 35, 3, whi[6])
    c.line(32, 7, 35, 4, cwh[4])
    c.px(34, 3, whi[6])

    # E. Right (x=36..43, y=2..13): Brass-Cradled Professor's Globe
    c.rect(38, 11, 41, 13, dkw[1])
    c.hline(38, 41, 12, yel[4])
    # Brass meridian ring
    c.ring(39.5, 6.8, 3.3, 4.2, yel[3])
    c.px(39, 3, yel[5])
    c.px(42, 6, yel[4])
    c.px(42, 8, yel[4])
    # Globe sphere
    c.ellipse(39.5, 6.8, 3.0, 3.0, blu[3])
    c.ellipse(39.0, 6.2, 2.0, 2.0, blu[4])
    c.px(38, 5, gls[5])   # ocean glint
    for gx, gy, gc in [(39, 6, fol[4]), (40, 6, fol[5]), (40, 7, strw[4]), (38, 8, fol[3]), (41, 8, fol[4])]:
        c.px(gx, gy, gc)

    return c


# ---------------------------------------------------------------------------
# 3. wz-w01-cls-student-dk (2x2 = 32x32, Class A)
# Slanted double oak school desk with ink pots, parchment rolls, and attached
# wooden bench.
# ---------------------------------------------------------------------------
def make_cls_student_dk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    red = R["red"]
    blu = R["blue"]
    mid = R["midori"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 29, 30, asp[0])

    # --- North Section: Slanted Double Oak School Desk (x=2..29, y=3..18) ---
    c.rect(2, 3, 29, 18, dkw[0])

    # Level top inkwell header rail (x=3..28, y=4..6)
    c.rect(3, 4, 28, 6, wod[4])
    c.hline(3, 28, 4, ced[5])
    c.hline(3, 28, 6, dkw[1])  # pen groove & slope hinge line
    # Twin sunken brass/ceramic ink pots (left x=7..8, right x=23..24)
    for ix in (7, 23):
        c.px(ix, 4, yel[4])
        c.px(ix + 1, 4, yel[3])
        c.px(ix, 5, kur[0])
        c.px(ix + 1, 5, whi[6])

    # Slanted 3/4 Double Oak Desktop (x=3..28, y=7..14 -> 8px deep writing plane!)
    c.rect(3, 7, 28, 13, ced[4])
    c.hline(3, 28, 7, ced[5])
    c.vline(15, 7, 13, wod[3])  # subtle center 2-student divider seam
    c.vline(16, 7, 13, ced[3])
    c.hline(3, 28, 14, ced[6])  # bright front desktop lip

    # Left Student Workspace: Unrolled parchment sheet + white feather quill
    c.rect(5, 8, 11, 12, cre[5])
    c.hline(5, 11, 8, cre[6])
    c.px(6, 9, red[3])
    c.hline(8, 10, 9, wod[2])
    c.hline(6, 9, 11, wod[2])
    c.line(12, 12, 13, 8, whi[6])
    c.px(13, 9, cwh[4])

    # Right Student Workspace: Tied parchment roll + green spell textbook
    c.rect(18, 8, 25, 9, cre[6])
    c.hline(18, 25, 9, cre[4])
    c.vline(21, 8, 9, red[4])   # crimson scroll ribbon
    c.rect(19, 10, 26, 13, mid[1])
    c.rect(20, 10, 25, 12, mid[4])
    c.px(22, 11, yel[4])        # gold book emblem
    c.hline(20, 25, 12, cre[5])

    # Under-Desk Book Cubby Shelf (x=3..28, y=15..18)
    c.rect(4, 15, 14, 17, dkw[1])
    c.rect(17, 15, 27, 17, dkw[1])
    c.rect(15, 15, 16, 17, wod[3])
    # Peeking books & scroll ends inside cubbies
    c.hline(6, 9, 16, red[3])
    c.hline(10, 12, 16, cre[5])
    c.hline(19, 22, 16, blu[3])
    c.hline(23, 25, 16, cre[5])
    c.hline(3, 28, 18, wod[3])

    # --- Cast-Iron S-Scroll Side Runner Frames connecting desk to bench ---
    for sx0, is_left in ((2, True), (27, False)):
        c.rect(sx0, 17, sx0 + 2, 28, kur[0])
        c.vline(sx0 + 1, 18, 27, stl[3] if is_left else kur[3])
        c.px(sx0 + 1, 20, stl[4])

    # --- South Section: Attached 2-Person Wooden Bench (x=3..28, y=19..28) ---
    # Bench backrest slat (y=19)
    c.hline(4, 27, 19, wod[4])
    c.hline(4, 27, 20, dkw[0])

    # 3/4 Bench Plank Seat (x=3..28, y=21..25 -> 4px deep visible seat plane!)
    c.rect(4, 21, 27, 23, ced[4])
    c.hline(4, 27, 22, wod[3])  # two-slat bench seam
    c.hline(4, 27, 24, ced[5])  # sunlit front edge of bench
    c.hline(4, 27, 25, wod[2])  # front seat apron

    # Center & corner cast-iron bench legs + open under-bench shadow gap
    c.rect(5, 26, 14, 27, asp[0])
    c.rect(17, 26, 26, 27, asp[0])
    c.rect(15, 25, 16, 28, kur[1])
    c.vline(15, 26, 27, stl[3])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w01-cls-cage-stand (2x2 = 32x32, Class A)
# Brass birdcage and glass terrarium resting on a carved oak demonstration table.
# ---------------------------------------------------------------------------
def make_cls_cage_stand() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    org = R["orange"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    stl = R["steel"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    sol = R["soil"]
    cre = R["cream"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 29, 30, asp[0])

    # --- Carved Oak Demonstration Table (x=2..29, y=13..29) ---
    # Rear legs & lower H-stretcher shelf (drawn behind front legs)
    for rx_l in (6, 24):
        c.rect(rx_l, 22, rx_l + 1, 27, dkw[1])
        c.vline(rx_l, 23, 26, wod[2])
    c.rect(6, 25, 25, 26, dkw[0])
    c.hline(7, 24, 25, wod[4])
    # Tiny jar of dried specimen feed on lower shelf
    c.rect(14, 23, 17, 25, gls[1])
    c.hline(14, 17, 23, yel[4])
    c.px(15, 24, str_col := R["straw"][4])
    c.px(16, 24, gls[4])

    # 3/4 Tabletop (x=2..29, y=13..19 -> 7px deep polished oak top!)
    c.rect(2, 13, 29, 22, dkw[0])
    c.rect(3, 14, 28, 18, wod[4])
    c.hline(3, 28, 14, wod[5])
    c.hline(4, 27, 16, ced[4])
    c.hline(3, 28, 19, ced[5])  # crisp front molded tabletop edge

    # Carved gothic drawer apron (y=20..22)
    c.rect(3, 20, 28, 21, wod[2])
    c.rect(5, 20, 13, 21, wod[3])
    c.rect(18, 20, 26, 21, wod[3])
    c.px(9, 20, yel[4])
    c.px(22, 20, yel[4])

    # Front turned oak legs (x=3..5 and x=26..28, y=22..29)
    for lx0 in (3, 26):
        c.rect(lx0, 22, lx0 + 2, 29, dkw[0])
        c.vline(lx0 + 1, 22, 27, ced[4] if lx0 == 3 else wod[3])
        c.px(lx0 + 1, 24, ced[5] if lx0 == 3 else ced[4])  # turned bead ring
        c.px(lx0 + 1, 28, yel[4])                          # brass foot ferrule

    # --- Left Prop: Domed Brass Birdcage with White Dove (x=4..14, y=1..16) ---
    c.hline(6, 14, 16, dkw[1])  # contact shadow on oak top
    # Top brass hanging ring
    c.rect(8, 1, 10, 2, yel[4])
    c.px(8, 1, yel[5])
    c.px(9, 2, yel[2])

    # Cage dark interior depth silhouette so bird & bright brass wires read crisply
    c.ellipse(9.0, 9.2, 4.6, 5.4, dkw[0])
    c.rect(5, 8, 13, 14, kur[1])

    # Wooden perch & plump white transfiguration dove inside cage
    c.hline(6, 12, 11, ced[4])
    c.rect(8, 8, 11, 10, whi[6])   # dove body
    c.px(10, 9, cwh[4])            # wing feather shade
    c.px(11, 9, cwh[4])
    c.px(12, 10, cwh[5])           # tail
    c.rect(8, 7, 9, 8, whi[6])     # head
    c.px(8, 7, kur[0])             # dark eye
    c.px(7, 7, org[4])             # tiny orange beak

    # Gleaming brass dome & vertical cage bars over interior
    c.hline(7, 11, 3, yel[5])
    c.hline(6, 12, 4, yel[4])
    c.px(7, 4, yel[5])
    c.hline(5, 13, 6, yel[4])      # upper brass hoop
    c.px(6, 6, yel[5])
    for bx, bcol in ((5, yel[5]), (7, yel[4]), (11, yel[4]), (13, yel[2])):
        c.vline(bx, 6, 13, bcol)
    c.px(9, 4, yel[5])
    c.px(9, 5, yel[4])
    c.px(9, 12, yel[3])
    c.px(9, 13, yel[3])

    # Circular 3/4 brass tray base (x=4..14, y=14..15)
    c.hline(4, 14, 14, yel[5])
    c.hline(4, 14, 15, yel[3])
    c.px(4, 15, wod[1])
    c.px(14, 15, wod[1])

    # --- Right Prop: Brass-Framed Glass Toad Terrarium (x=16..27, y=6..16) ---
    c.hline(17, 28, 17, dkw[1])  # table shadow
    # 3/4 Vented Brass & Screen Lid (y=6..9)
    c.rect(16, 6, 27, 16, gls[0])
    c.rect(17, 7, 26, 8, stl[2])
    for sx in range(18, 26, 2):
        c.px(sx, 7, stl[4])
    c.hline(16, 27, 6, yel[3])
    c.hline(16, 27, 9, yel[5])   # bright front brass lid rim
    c.hline(21, 22, 5, yel[5])   # tiny brass lid knob

    # Glass tank walls, damp moss substrate & plump green toad (y=10..15)
    c.rect(17, 10, 26, 13, gls[2])
    c.vline(16, 6, 16, yel[4])   # left brass corner frame
    c.vline(27, 6, 16, yel[2])   # right brass corner frame
    c.hline(16, 27, 16, yel[3])  # bottom brass tray frame
    # Damp moss & soil floor inside glass
    c.hline(17, 26, 14, mos[3])
    c.hline(17, 26, 15, sol[2])
    c.px(18, 14, mos[4])
    c.px(25, 14, mos[4])

    # Plump green transfiguration toad sitting inside (x=20..24, y=11..14)
    c.rect(20, 12, 24, 14, fol[3])
    c.rect(20, 11, 22, 12, fol[4])
    c.px(22, 12, grn[4])         # bright green back wart highlight
    c.px(23, 13, fol[2])
    c.px(20, 13, cre[5])         # cream vocal sac throat
    c.px(20, 11, yel[5])         # golden eye ring
    c.px(21, 11, kur[0])         # pupil

    # Crisp glass reflection glints on front glass pane
    c.px(18, 10, gls[6])
    c.px(18, 11, gls[5])
    c.px(19, 11, gls[5])
    c.px(25, 11, gls[4])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w01-cls-dark-cabinet (2x3 = 32x48, Class A)
# Iron-banded dark mahogany wardrobe trembling slightly with brass locks and
# silver ward runes.
# ---------------------------------------------------------------------------
def make_cls_dark_cabinet() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    aka = R["aka"]
    cha = R["cha"]
    dkw = R["darkwood"]
    stl = R["steel"]
    kur = R["kuro"]
    yel = R["yellow"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    tea = R["teal"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 28, 46, asp[0])

    # --- Gothic Pediment Crest & Spiked Iron Finials (y=1..5) ---
    c.vline(15, 1, 4, stl[4])
    c.vline(16, 2, 4, kur[1])
    c.rect(12, 3, 19, 5, aka[0])
    c.rect(13, 4, 18, 5, cha[2])
    for fx in (5, 26):
        c.px(fx, 3, stl[4])
        c.px(fx, 4, kur[2])

    # --- Main Wardrobe Silhouette (x=4..27, y=5..45) ---
    c.rect(4, 5, 27, 42, aka[0])

    # 1) 3/4 Top Mahogany Roof Deck (y=5..12 -> 8px deep visible 3/4 top surface!)
    c.rect(5, 6, 26, 11, aka[2])
    c.hline(5, 26, 6, cha[2])
    c.hline(6, 25, 8, cha[3])
    c.hline(6, 25, 10, aka[3])
    # Wrought-iron corner top brackets
    c.rect(5, 6, 7, 11, stl[2])
    c.vline(5, 6, 11, stl[4])
    c.rect(24, 6, 26, 11, kur[2])
    # Inlaid glowing silver ward sigil on top plane
    c.frame(13, 7, 18, 10, gls[4])
    c.px(14, 8, whi[6])
    c.px(17, 9, cwh[5])

    # Overhanging iron-bound cornice molding (y=12..14)
    c.hline(4, 27, 12, cha[4])   # bright sunlit front roof lip
    c.hline(4, 27, 13, stl[3])   # iron cornice band
    c.hline(5, 26, 14, ink[0])   # deep overhang shadow

    # 2) Double Mahogany Doors & Slightly Ajar Trembling Center Crack (y=15..40)
    c.rect(5, 15, 6, 40, cha[3])     # sunlit left mahogany stile
    c.rect(25, 15, 26, 40, aka[1])   # shaded right mahogany stile
    c.rect(7, 15, 14, 40, aka[2])    # left door
    c.rect(17, 15, 24, 40, cha[2])   # right door

    # Recessed upper & lower gothic door panels
    for dx0 in (8, 18):
        for py0, py1 in ((18, 24), (29, 35)):
            c.rect(dx0, py0, dx0 + 4, py1, aka[1])
            c.vline(dx0 + 4, py0, py1, cha[3])
            c.hline(dx0, dx0 + 4, py1, cha[3])

    # Slightly ajar 1px dark central crack (x=15) with eerie sealed creature eye glint!
    c.vline(15, 15, 40, ink[0])
    c.vline(16, 15, 40, cha[3])
    c.px(15, 20, gls[6])  # eerie pale-cyan boggart glint peeking through crack
    c.px(15, 22, tea[4])

    # 3) Three Heavy Wrought-Iron Straps Bolted Across Wardrobe (y=16..17, 26..27, 36..37)
    for sy in (16, 26, 36):
        c.hline(5, 26, sy, stl[4])
        c.hline(5, 26, sy + 1, kur[2])
        c.px(15, sy, ink[0])  # split at door seam
        for rx_r in (6, 11, 20, 25):
            c.px(rx_r, sy, stl[6])  # silver rivet heads

    # 4) Crisp Glowing Silver-Cyan Ward Runes on all 4 Door Panels
    # Upper-Left Rune (Algiz ward)
    for rx, ry in [(10, 19), (10, 20), (10, 21), (10, 22), (10, 23), (9, 20), (11, 20)]:
        c.px(rx, ry, whi[6] if rx == 10 else gls[5])
    # Upper-Right Rune (Othala diamond seal)
    for rx, ry in [(20, 19), (19, 20), (21, 20), (19, 21), (21, 21), (20, 22), (19, 23), (21, 23)]:
        c.px(rx, ry, cwh[5])
    c.px(20, 19, whi[6])
    # Lower-Left Rune (Binding thorn)
    for rx, ry in [(9, 30), (9, 31), (9, 32), (9, 33), (9, 34), (10, 31), (11, 32), (10, 33)]:
        c.px(rx, ry, whi[6] if rx == 9 else gls[5])
    # Lower-Right Rune (Crossed seal)
    for rx, ry in [(19, 30), (21, 30), (20, 31), (20, 32), (19, 33), (21, 33), (20, 34)]:
        c.px(rx, ry, cwh[5])
    c.px(20, 31, whi[6])

    # 5) Heavy Crossed Iron Chains & Swinging Brass Padlocks over Center Seam
    c.line(11, 25, 20, 29, stl[5])
    c.line(11, 29, 20, 25, stl[4])
    # Upper brass hasp lock (y=16..18)
    c.rect(14, 16, 16, 18, yel[4])
    c.px(14, 16, yel[5])
    # Large tilted heavy brass padlock at center (x=14..17, y=27..31)
    c.hline(15, 16, 26, stl[5])      # steel shackle
    c.rect(13, 27, 18, 31, dkw[0])
    c.rect(14, 27, 17, 30, yel[4])
    c.hline(14, 17, 27, yel[5])
    c.px(15, 29, dkw[1])             # keyhole

    # 6) Heavy Carved Plinth & Clawed Bracket Feet (y=41..45)
    c.hline(4, 27, 41, cha[4])
    c.hline(4, 27, 42, aka[1])
    # Left & Right clawed feet + arched under-cabinet gap
    c.rect(4, 43, 8, 45, aka[0])
    c.rect(5, 43, 7, 44, cha[3])
    c.px(5, 45, stl[3])
    c.rect(23, 43, 27, 45, aka[0])
    c.rect(24, 43, 26, 44, aka[2])
    c.px(26, 45, stl[2])
    c.rect(9, 43, 22, 44, asp[0])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w01-cls-skeleton-md (3x3 = 48x48, Class A)
# Museum-style oak pedestal mounting an articulated miniature dragon skull and
# spine specimen.
# ---------------------------------------------------------------------------
def make_cls_skeleton_md() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    mid = R["midori"]
    yel = R["yellow"]
    cre = R["cream"]
    whi = R["white"]
    stn = R["stone"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 44, 46, asp[0])

    # --- 1) Museum-Style Carved Oak Display Pedestal (x=4..43, y=26..44) ---
    c.rect(4, 26, 43, 44, dkw[0])

    # 3/4 Top Deck inlaid with deep-emerald museum baize mat (y=26..33 -> 8px top plane!)
    c.rect(5, 27, 42, 32, wod[5])
    c.hline(5, 42, 27, wod[4])
    c.rect(7, 28, 40, 31, mid[1])    # emerald velvet specimen deck
    c.hline(7, 40, 28, mid[2])
    # Cast shadow of dragon skeleton onto velvet deck
    c.hline(11, 36, 29, mid[0])
    c.hline(14, 34, 30, mid[0])
    # Corner gold trim studs on velvet mat
    for gx, gy in [(7, 28), (40, 28), (7, 31), (40, 31)]:
        c.px(gx, gy, yel[3])
    c.hline(5, 42, 33, ced[5])       # bright sunlit oak bullnose front edge
    c.hline(5, 42, 34, dkw[1])       # under-lip shadow

    # Pedestal Front Elevation with Recessed Panels & Engraved Brass Plaque (y=35..44)
    c.rect(5, 35, 42, 42, wod[3])
    c.vline(5, 35, 42, ced[4])
    c.vline(42, 35, 42, wod[1])
    for rx0, rx1 in ((8, 16), (31, 39)):
        c.rect(rx0, 36, rx1, 41, dkw[1])
        c.rect(rx0 + 1, 37, rx1, 41, wod[2])
        c.hline(rx0 + 1, rx1, 41, ced[3])

    # Center Engraved Brass Museum Plaque (x=19..28, y=36..41)
    c.rect(19, 36, 28, 41, dkw[1])
    c.rect(20, 37, 27, 40, yel[4])
    c.hline(20, 26, 37, yel[5])
    for tx in (21, 23, 24, 26):
        c.px(tx, 38, wod[2])
    for tx in (22, 24, 25):
        c.px(tx, 39, wod[2])

    # Stepped oak plinth base (y=43..44)
    c.hline(4, 43, 43, ced[4])
    c.px(4, 43, dkw[0])
    c.px(43, 43, dkw[0])
    c.hline(4, 43, 44, dkw[0])

    # --- 2) Twin Vertical Brass Mounting Armature Rods (x=16 and x=32) ---
    for rx_m, top_y in ((16, 12), (32, 10)):
        c.hline(rx_m - 1, rx_m + 1, 30, yel[4])
        c.px(rx_m - 1, 30, yel[5])
        c.vline(rx_m, top_y, 29, yel[4])
        c.vline(rx_m + 1, top_y + 1, 29, dkw[2])

    # --- 3) Articulated Miniature Dragon Skull, Spine, 3D Ribcage & Tail (y=2..26) ---
    # Far-side inner ribs (drawn first in darker ivory cre[2..3] for hollow 3D ribcage volume!)
    for fx_r in (21, 24, 27, 30):
        c.vline(fx_r, 11, 18, cre[2])
        c.px(fx_r + 1, 18, cre[1])

    # Sweeping Dragon Horns (far horn + sunlit near horn, x=11..21, y=2..7)
    # Far horn
    for hx, hy in [(12, 6), (14, 4), (16, 3), (18, 2), (19, 2)]:
        c.px(hx, hy, cre[3])
        c.px(hx, hy + 1, stn[0])
    # Near horn (bright ivory)
    for hx, hy in [(12, 7), (14, 6), (16, 5), (18, 4), (20, 3), (21, 3)]:
        c.px(hx, hy - 1, stn[0])
        c.px(hx, hy, whi[6] if hx < 18 else cre[5])
        c.px(hx, hy + 1, cre[3])

    # Dragon Skull (x=3..15, y=7..18, facing left-forward)
    c.rect(7, 7, 15, 13, stn[0])
    c.rect(8, 8, 14, 12, cre[5])
    c.hline(8, 13, 8, whi[6])        # sunlit brow ridge
    # Deep hollow eye socket
    c.rect(9, 9, 11, 11, ink[0])
    c.px(12, 10, cre[4])
    # Elongated toothed upper snout (x=3..8, y=10..14)
    c.rect(3, 10, 8, 13, stn[0])
    c.rect(4, 10, 8, 12, cre[5])
    c.hline(4, 7, 10, whi[6])
    c.px(3, 11, cre[5])
    c.px(4, 11, ink[0])              # nasal cavity
    # Sharp upper fangs
    for tx in (4, 6, 8):
        c.px(tx, 14, whi[6])
    # Hinged open lower mandible jawbone (x=5..14, y=14..18)
    c.line(13, 13, 6, 17, stn[0])
    c.line(13, 14, 5, 16, cre[4])
    c.line(9, 16, 5, 16, cre[5])
    c.hline(5, 10, 17, stn[0])
    c.px(6, 15, whi[6])              # lower canine

    # Articulated S-Curved Vertebral Column & Curled Tail (x=15..44, y=7..25)
    spine_pts = [
        (15, 10), (17, 10), (19, 9), (21, 8), (23, 8), (25, 8), (27, 8),
        (29, 8), (31, 9), (33, 10), (35, 11), (37, 13), (39, 15), (41, 17),
        (42, 19), (43, 21), (42, 23), (40, 24), (38, 24), (37, 23),
    ]
    for idx, (sx, sy) in enumerate(spine_pts):
        # Dark bone under-contour
        c.rect(sx, sy, sx + 1, sy + 2, stn[0])
        # Individual segmented ivory vertebra bead
        vcol = whi[6] if idx % 2 == 0 else cre[5]
        c.px(sx, sy, vcol)
        c.px(sx + 1, sy, cre[4])
        c.px(sx, sy + 1, cre[3])
        # Spiky dorsal neural crest spines along neck & back
        if 1 <= idx <= 11 and idx % 2 == 1:
            c.px(sx, sy - 1, cre[5])
            c.px(sx + 1, sy - 2, whi[6])

    # 5 Crisp Foreground Curved Ivory Ribs (x=20, 23, 26, 29, 32)
    rib_specs = [(20, 9, 18), (23, 9, 20), (26, 9, 20), (29, 9, 19), (32, 10, 18)]
    for rx_f, ry0, ry1 in rib_specs:
        c.vline(rx_f - 1, ry0 + 1, ry1 - 1, whi[6])
        c.vline(rx_f, ry0 + 1, ry1 - 1, cre[4])
        c.vline(rx_f + 1, ry0 + 2, ry1 - 1, stn[0])
        c.px(rx_f, ry1, cre[5])      # inward-curved sternum tip
        c.px(rx_f + 1, ry1, cre[3])

    # Folded skeletal wing-root / forelimb & 3 claws (x=17..20, y=14..23)
    c.line(19, 11, 17, 16, cre[5])
    c.line(17, 16, 19, 20, whi[6])
    c.px(18, 21, whi[6])
    c.px(19, 22, cre[5])
    c.px(20, 21, cre[4])

    # Pelvic hip bone & rear leg femur/claw (x=34..37, y=12..22)
    c.rect(34, 12, 36, 14, cre[5])
    c.line(35, 14, 34, 19, cre[4])
    c.line(34, 19, 36, 22, cre[5])
    c.px(35, 22, whi[6])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w01-cls-wand-target (2x3 = 32x48, Class A)
# Armored wooden spell-practice dummy with rune target bullseye painted on
# its torso.
# ---------------------------------------------------------------------------
def make_cls_wand_target() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    stl = R["steel"]
    kur = R["kuro"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    whi = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(6, 44, 27, 46, asp[0])

    # --- 1) Octagonal 3/4 Oak & Iron Practice Base (x=5..26, y=35..44) ---
    c.rect(5, 35, 26, 44, dkw[0])
    # Trim corners for true octagonal base silhouette
    for cx_cut, cy_cut in [
        (5, 35), (6, 35), (5, 36), (25, 35), (26, 35), (26, 36),
        (5, 43), (5, 44), (6, 44), (26, 43), (25, 44), (26, 44),
    ]:
        c.px(cx_cut, cy_cut, None)
    c.shadow_under(6, 27, 44, 46, asp[0])

    # 3/4 Octagonal Oak Top Deck (y=36..41 -> 6px deep visible platform top!)
    for py in range(36, 42):
        inset = 2 if py in (36, 41) else 1
        c.hline(5 + inset, 26 - inset, py, wod[4] if py % 2 == 0 else ced[4])
    c.hline(7, 24, 41, ced[5])       # sunlit front platform bevel
    c.hline(7, 24, 42, wod[3])       # front thickness
    c.hline(7, 24, 43, wod[1])
    # Iron corner bolt plates on platform top
    for bx, by in [(8, 37), (23, 37), (8, 40), (23, 40)]:
        c.px(bx, by, stl[5])

    # Central Oak Post & Heavy Steel Rebound Spring (x=12..19, y=28..39)
    c.rect(12, 38, 19, 39, kur[1])
    c.hline(13, 18, 38, stl[4])
    c.rect(14, 28, 17, 38, dkw[0])
    c.vline(15, 28, 37, wod[4])
    c.vline(16, 28, 37, wod[2])
    # Steel spring coils
    for sy in (31, 33, 35, 37):
        c.hline(13, 18, sy, stl[4])
        c.px(13, sy, stl[6])
        c.px(18, sy, stl[2])

    # --- 2) Cross-Spar Arms, Straw Padding & Iron Buckler Shield (y=15..23) ---
    # Left padded spar arm (x=1..8, y=15..19)
    c.rect(2, 15, 8, 18, dkw[0])
    c.hline(3, 7, 16, ced[4])
    c.hline(3, 7, 17, wod[3])
    # Bound straw cuff & frayed wisps
    c.rect(3, 15, 6, 19, strw[2])
    c.rect(3, 15, 5, 18, strw[4])
    c.px(4, 15, strw[5])
    c.px(1, 16, strw[4])
    c.px(1, 18, strw[3])
    c.vline(5, 15, 18, wod[2])  # rope lashing

    # Right arm & strapped round iron buckler shield (x=23..30, y=14..23)
    c.rect(23, 15, 27, 18, dkw[0])
    c.hline(24, 26, 16, wod[4])
    c.ellipse(27.5, 18.8, 2.6, 4.2, kur[0])
    c.ellipse(27.5, 18.8, 1.8, 3.3, stl[3])
    c.vline(27, 16, 21, stl[5])
    c.px(28, 18, yel[5])        # gleaming brass shield boss
    c.px(28, 19, yel[3])

    # --- 3) Armored Wooden & Straw-Stuffed Barrel Torso (x=8..23, y=11..30) ---
    # Frayed golden straw fringe bursting below armor waist (y=28..30)
    for sx in range(9, 23):
        c.px(sx, 28, strw[4] if sx % 2 == 0 else strw[3])
        if sx % 3 != 1:
            c.px(sx, 29, strw[5] if sx % 2 == 0 else strw[2])
        if sx in (10, 14, 18, 21):
            c.px(sx, 30, strw[3])

    # Barrel wooden cuirass silhouette
    c.rect(8, 12, 23, 27, dkw[0])
    c.rect(9, 13, 22, 26, wod[3])
    c.rect(9, 13, 12, 26, ced[4])    # top-left cylindrical sunlight
    c.vline(10, 14, 25, ced[5])
    c.rect(20, 13, 22, 26, wod[2])   # right cylindrical shade

    # 3/4 Riveted Steel Shoulder Pauldrons & Gorget Neck Plane (y=11..16)
    c.rect(11, 11, 20, 13, kur[1])
    c.hline(12, 19, 11, stl[5])      # visible 3/4 steel gorget collar ring
    c.hline(12, 19, 12, stl[3])
    # Left & Right iron pauldrons
    c.rect(7, 12, 11, 16, kur[0])
    c.rect(8, 12, 10, 15, stl[4])
    c.px(8, 12, stl[6])
    c.px(9, 14, stl[6])
    c.rect(20, 12, 24, 16, kur[0])
    c.rect(21, 12, 23, 15, stl[3])
    c.px(21, 12, stl[4])

    # Steel waist belt & brass buckle (y=26..27)
    c.hline(8, 23, 26, stl[4])
    c.hline(8, 23, 27, kur[1])
    c.rect(15, 26, 16, 27, yel[5])

    # Crisp Painted Rune Target Bullseye on Torso (cx=15.5, cy=19.5)
    c.ring(15.5, 19.5, 4.1, 5.2, whi[6])
    c.ring(15.5, 19.5, 2.6, 4.0, red[3])
    c.ring(15.5, 19.5, 1.3, 2.5, cre[6])
    c.rect(15, 19, 16, 20, red[4])
    c.px(15, 19, yel[5])
    # 4 Painted white rune ticks around bullseye
    for rx_t, ry_t in [(15, 13), (16, 13), (10, 19), (21, 19), (15, 25)]:
        c.px(rx_t, ry_t, cwh[5])
    # Scorched wand-blast char mark with glowing orange ember on lower-left rib!
    c.rect(10, 22, 11, 23, kur[0])
    c.px(11, 22, org[4])

    # --- 4) Burlap/Straw Dummy Head & 3/4 Domed Steel Kettle-Helm (y=2..11) ---
    c.rect(11, 6, 20, 10, dkw[0])
    c.rect(12, 7, 19, 10, strw[4])
    c.vline(12, 7, 10, strw[5])
    c.vline(19, 7, 10, strw[2])
    c.px(14, 9, wod[2])  # stitched burlap X-mark
    c.px(17, 9, wod[2])

    # 3/4 Domed Steel Kettle-Helm (x=9..22, y=2..7)
    c.hline(12, 19, 2, kur[1])
    c.rect(11, 3, 20, 5, stl[3])
    c.rect(12, 3, 15, 4, stl[5])
    c.px(13, 3, stl[6])              # top-left helmet dome gleam
    c.hline(9, 22, 5, kur[1])
    c.hline(9, 22, 6, stl[5])        # flared 3/4 helmet brim
    c.hline(10, 21, 7, kur[0])       # visor shadow

    return c


# ---------------------------------------------------------------------------
# 8. wz-w01-cls-map-easel (2x3 = 32x48, Class A)
# Wooden tripod easel holding an unrolled parchment map of enchanted realms
# and castles.
# ---------------------------------------------------------------------------
def make_cls_map_easel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    cre = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    yel = R["yellow"]
    red = R["red"]
    nav = R["navy"]
    blu = R["blue"]
    til = R["tile"]
    fol = R["foliage"]
    stn = R["stone"]
    asp = R["asphalt"]

    # Tripod ground contact shadows (connecting rear leg at y=41 to front legs at y=45)
    c.rect(15, 40, 20, 41, asp[0])
    c.line(6, 45, 16, 41, asp[0])
    c.line(7, 45, 17, 41, asp[0])
    c.line(26, 45, 16, 41, asp[0])
    c.rect(5, 45, 8, 46, asp[0])
    c.rect(25, 45, 28, 46, asp[0])

    # --- 1) Tripod Oak Easel Frame (Rear leg, Top mast finial, Splayed front legs) ---
    # Rear third support leg receding backward (x=15..16, y=31..41)
    c.rect(15, 31, 16, 41, dkw[0])
    c.vline(15, 32, 40, wod[2])

    # Top mast head & brass clamp screw (x=14..17, y=1..6)
    c.rect(14, 1, 17, 5, dkw[0])
    c.rect(15, 2, 16, 5, ced[4])
    c.px(15, 4, yel[5])
    c.px(16, 4, yel[3])

    # Splayed front oak legs (y=31..45) + horizontal cross-brace (y=37..38)
    c.rect(7, 37, 24, 38, dkw[0])
    c.hline(8, 23, 37, ced[4])
    for step in range(15):
        ly = 31 + step
        lx = 8 - (step * 3) // 14
        rx = 23 + (step * 3) // 14
        c.px(lx - 1, ly, dkw[0])
        c.px(lx, ly, ced[4])
        c.px(lx + 1, ly, wod[3])
        c.px(lx + 2, ly, dkw[0])

        c.px(rx - 2, ly, dkw[0])
        c.px(rx - 1, ly, ced[3])
        c.px(rx, ly, wod[2])
        c.px(rx + 1, ly, dkw[0])

    # --- 2) Unrolled Enchanted Parchment Map & Mahogany Scroll Dowels (x=2..29, y=6..31) ---
    # Top 3/4 Turned Mahogany Scroll Rod & Gilded Brass Finials (y=6..8)
    c.rect(4, 6, 27, 8, aka[0])
    c.hline(5, 26, 6, cha[4])   # sunlit top of scroll bar
    c.hline(5, 26, 7, aka[2])
    for fx0 in (2, 28):
        c.rect(fx0, 6, fx0 + 1, 8, dkw[0])
        c.px(fx0, 6, yel[5])
        c.px(fx0 + 1, 7, yel[4])

    # Wooden easel backing edges & Warm Aged Parchment Canvas (x=4..27, y=9..27)
    c.rect(4, 9, 27, 28, dkw[0])
    c.rect(5, 9, 26, 27, cre[5])
    c.hline(5, 25, 9, cre[6])
    c.vline(5, 9, 26, cre[6])
    c.vline(26, 9, 27, cre[3])  # aged right margin
    c.hline(6, 26, 27, kin[3])

    # --- Illustrated Map of Enchanted Realms & Castles ---
    # Enchanted Sea & Foam Coastline (bottom-left x=5..15, y=20..26)
    for sy in range(20, 27):
        sx_end = 15 - (sy - 20) // 2
        c.hline(5, sx_end, sy, til[4] if sy % 2 == 0 else til[5])
        c.px(sx_end + 1, sy, whi[6])  # coastline surf highlight
    c.hline(7, 9, 23, blu[3])
    c.hline(10, 12, 25, blu[3])

    # Winding River from northern peaks into sea
    for rx_w, ry_w in [(18, 14), (17, 15), (16, 17), (15, 18), (14, 19), (13, 20)]:
        c.px(rx_w, ry_w, blu[3])

    # Northern Dragonspine Mountain Peaks (x=14..24, y=10..14)
    for pk_x, pk_y in ((16, 10), (20, 10), (23, 11)):
        c.px(pk_x, pk_y, whi[6])          # snow peak
        c.px(pk_x - 1, pk_y + 1, stn[4])  # sunlit left slope
        c.px(pk_x, pk_y + 1, stn[3])
        c.px(pk_x + 1, pk_y + 1, stn[1])  # shaded right slope
        c.hline(pk_x - 2, pk_x - 1, pk_y + 2, stn[3])
        c.hline(pk_x, pk_x + 2, pk_y + 2, stn[2])

    # Forbidden Emerald Forest (x=6..12, y=11..16)
    for fx, fy, fc in [
        (7, 11, fol[4]), (8, 11, fol[3]), (10, 12, fol[4]), (6, 13, fol[3]),
        (7, 13, fol[2]), (9, 13, fol[4]), (11, 13, fol[2]), (7, 15, fol[3]),
        (8, 14, fol[4]), (10, 15, fol[2]),
    ]:
        c.px(fx, fy, fc)

    # Enchanted Wizard Castle Icon with Three Crimson/Navy Spires (x=17..22, y=15..20)
    c.rect(17, 18, 22, 20, stn[2])
    c.rect(18, 18, 21, 20, stn[4])
    c.px(19, 20, dkw[1])                  # castle gate arch
    for tx, ty, tcol in ((17, 16, red[3]), (19, 15, red[4]), (22, 16, nav[3])):
        c.px(tx, ty, tcol)
        c.px(tx, ty + 1, stn[3])
    c.px(20, 14, yel[5])                  # tiny golden castle pennant

    # Dotted crimson ley-line route & Golden Compass Rose (bottom-right)
    for lx, ly in [(9, 17), (11, 18), (13, 17), (16, 19)]:
        c.px(lx, ly, red[3])
    c.px(23, 24, yel[4])
    c.px(22, 24, yel[3])
    c.px(24, 24, yel[3])
    c.px(23, 25, yel[3])
    c.px(23, 23, red[4])                  # north compass point

    # --- 3) Rolled Bottom Scroll & Projecting 3/4 Oak Easel Ledge Tray (y=27..31) ---
    c.hline(5, 26, 27, cre[6])            # rolled lower parchment curl
    c.hline(5, 26, 28, cre[3])
    c.px(3, 28, yel[4])
    c.px(28, 28, yel[4])

    c.rect(2, 29, 29, 31, dkw[0])
    c.hline(3, 28, 29, ced[5])            # visible 3/4 tray ledge
    c.hline(3, 28, 30, wod[3])            # front tray lip
    # Slim wooden lecture pointer wand resting in tray
    c.hline(8, 20, 29, dkw[2])
    c.px(21, 29, whi[6])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w01-cls-quill-cart (2x2 = 32x32, Class A)
# Rolling oak cart neatly stocked with tied parchment scrolls, ink bottles,
# and white feather quills.
# ---------------------------------------------------------------------------
def make_cls_quill_cart() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    aka = R["aka"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    red = R["red"]
    blu = R["blue"]
    gls = R["glass"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 29, 30, asp[0])

    # Rear caster wheels (drawn slightly higher/darker for true 3/4 depth)
    for wx in (8, 24):
        c.rect(wx, 24, wx + 2, 27, kur[0])
        c.px(wx + 1, 25, stl[3])

    # --- Brass & Turned-Oak Push Handle on Left (x=1..4, y=10..14) ---
    c.hline(2, 4, 10, yel[4])
    c.hline(2, 4, 13, yel[3])
    c.rect(1, 9, 2, 14, dkw[0])
    c.vline(1, 10, 13, ced[5])

    # --- Corner Oak Uprights & Lower 3/4 Scroll Shelf (x=4..27, y=16..25) ---
    c.rect(4, 16, 6, 25, dkw[0])
    c.vline(5, 16, 24, ced[4])
    c.rect(25, 16, 27, 25, dkw[0])
    c.vline(26, 16, 24, wod[3])

    # Lower 3/4 shelf tray (y=21..25)
    c.rect(4, 21, 27, 25, dkw[0])
    c.rect(5, 22, 26, 23, wod[3])
    c.hline(5, 26, 24, ced[4])

    # Neatly Stacked Bundled Parchment Scrolls on Lower Shelf (x=6..25, y=17..23)
    # Bottom row of 5 scrolls + upper nested row of 3 scrolls showing spiral ends & ribbons
    bottom_scrolls = [(6, red[4]), (10, blu[3]), (14, red[4]), (18, blu[3]), (22, red[4])]
    for sx, rib_col in bottom_scrolls:
        c.rect(sx, 19, sx + 3, 23, dkw[1])
        c.rect(sx, 19, sx + 2, 21, cre[5])
        c.hline(sx, sx + 2, 19, cre[6])
        c.px(sx + 1, 20, rib_col)         # colored ribbon band
        # Circular spiral scroll end facing front
        c.rect(sx + 1, 21, sx + 2, 22, cre[4])
        c.px(sx + 1, 22, wod[2])          # spiral core

    upper_scrolls = [(8, blu[4]), (13, red[4]), (18, yel[4])]
    for sx, rib_col in upper_scrolls:
        c.rect(sx, 17, sx + 3, 19, dkw[1])
        c.hline(sx, sx + 2, 17, cre[6])
        c.hline(sx, sx + 2, 18, cre[4])
        c.px(sx + 1, 17, rib_col)
        c.px(sx + 2, 18, wod[2])

    # Front Spoked Brass-Hub Caster Wheels (x=5..8 and x=21..24, y=25..29)
    for wx in (5, 21):
        c.rect(wx, 25, wx + 3, 29, kur[0])
        c.px(wx, 25, None)
        c.px(wx + 3, 25, None)
        c.px(wx, 29, None)
        c.px(wx + 3, 29, None)
        c.shadow_under(wx, wx + 3, 28, 30, asp[0])
        c.rect(wx + 1, 26, wx + 2, 28, stl[4])
        c.px(wx + 1, 27, yel[5])          # gleaming brass hub

    # --- Upper 3/4 Partitioned Oak Supply Tray (x=4..27, y=7..16) ---
    c.rect(4, 7, 27, 16, dkw[0])
    c.rect(5, 8, 26, 12, wod[2])          # 3/4 recessed tray interior
    c.hline(5, 26, 7, ced[4])             # rear upper rim
    c.vline(4, 7, 15, ced[4])             # left upper rim
    c.vline(14, 8, 12, ced[4])            # center wooden compartment divider

    # Left Compartment: Glazed Quill Pots & 4 Fanning White Feather Quills (y=2..12)
    c.rect(6, 8, 9, 12, aka[1])
    c.hline(6, 9, 8, yel[4])
    c.rect(10, 8, 13, 12, aka[2])
    c.hline(10, 13, 8, yel[4])
    # 4 crisp white feather quills fanning upward above the cart rim!
    c.line(7, 8, 5, 3, whi[6])
    c.line(6, 6, 5, 4, cwh[4])
    c.line(8, 8, 8, 2, whi[6])
    c.vline(9, 2, 5, cwh[5])
    c.line(11, 8, 12, 2, whi[6])
    c.vline(11, 3, 6, cwh[4])
    c.line(12, 8, 14, 4, whi[6])
    c.px(14, 5, cwh[4])

    # Right Compartment: Neat Rows of Glass Ink Bottles (black, royal blue, crimson)
    bottles = [
        (16, kur[1], kur[2], gls[5], ced[4]),
        (19, blu[2], blu[4], gls[6], ced[4]),
        (23, red[2], red[4], gls[5], yel[4]),
    ]
    for bx, dark_c, mid_c, glint_c, cap_c in bottles:
        c.rect(bx, 7, bx + 2, 12, gls[0])
        c.hline(bx + 1, bx + 1, 6, cap_c)   # cork / brass stopper
        c.rect(bx + 1, 8, bx + 2, 11, mid_c)
        c.vline(bx + 2, 8, 11, dark_c)
        c.px(bx + 1, 8, glint_c)            # glass shoulder specular highlight
        c.px(bx + 1, 10, cre[6])            # tiny apothecary ink label

    # Front Oak Tray Wall with Brass Corner Clasps & Inventory Plate (y=13..15)
    c.hline(4, 27, 13, ced[5])              # crisp sunlit front lip of upper tray
    c.rect(5, 14, 26, 15, wod[4])
    for cx_b in (5, 25):
        c.rect(cx_b, 13, cx_b + 1, 15, yel[4])
        c.px(cx_b, 13, yel[5])
    c.rect(14, 14, 17, 15, yel[4])          # small brass plaque

    return c


# ---------------------------------------------------------------------------
# 10. wz-w01-cls-chalk-rune (3x3 = 48x48, Class C, decal=True)
# Walkable chalk-drawn spell practice circle with directional wand runes on
# stone floor.
# ---------------------------------------------------------------------------
def make_cls_chalk_rune() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    pav = R["pavement"]
    con = R["concrete"]
    whi = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    yel = R["yellow"]
    gls = R["glass"]

    cx, cy = 23.5, 23.5

    # --- 1) Organic Circular Cut-Flagstone Floor Medallion (Class C flat decal, NO box!) ---
    for y in range(48):
        for x in range(48):
            d = math.hypot(x - cx, y - cy)
            if d <= 21.3:
                # Carve subtle organic masonry notches along outer perimeter
                angle_notch = ((x * 7 + y * 13) % 11 == 0) and d > 20.5
                if angle_notch:
                    continue
                if d > 20.2:
                    c.px(x, y, pav[1])
                else:
                    # Subtle flagstone block variation + scuffed chalk dust in center
                    is_mortar = (x in (15, 32)) or (y in (15, 32))
                    if is_mortar:
                        c.px(x, y, pav[1])
                    elif (x == 16 and y != 15 and y != 32) or (y == 16 and x != 15 and x != 32):
                        c.px(x, y, pav[3])
                    else:
                        c.px(x, y, pav[2])

    # Soft scuffed chalk-dust smudge aura under main rings & center stance circle
    c.ring(cx, cy, 17.5, 19.6, pav[3])
    c.ring(cx, cy, 12.6, 14.5, pav[3])
    c.ellipse(cx, cy, 6.2, 6.2, pav[3])
    for dx, dy in [(18, 19), (28, 18), (20, 29), (29, 27), (13, 24), (34, 22)]:
        c.px(dx, dy, con[3])

    # --- 2) Crisp Chalk Concentric Rings & Inscribed Ley-Line Triangle ---
    # Outer chalk ring (r=18.2..19.2) & Middle chalk ring (r=13.1..14.1)
    c.ring(cx, cy, 18.1, 19.2, cwh[4])
    c.ring(cx, cy, 13.0, 14.1, cwh[4])

    # Bright chalk highlights along rings for authentic hand-drawn chalk texture
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        ox = int(round(cx + 18.6 * math.cos(rad)))
        oy = int(round(cy + 18.6 * math.sin(rad)))
        c.px(ox, oy, whi[6])
        mx = int(round(cx + 13.5 * math.cos(rad)))
        my = int(round(cy + 13.5 * math.sin(rad)))
        if deg % 30 == 0:
            c.px(mx, my, whi[5])

    # 4 Diagonal Intercardinal Compass Ticks bridging outer & middle rings
    for deg in (45, 135, 225, 315):
        rad = math.radians(deg)
        x0 = int(round(cx + 13.8 * math.cos(rad)))
        y0 = int(round(cy + 13.8 * math.sin(rad)))
        x1 = int(round(cx + 18.5 * math.cos(rad)))
        y1 = int(round(cy + 18.5 * math.sin(rad)))
        c.line(x0, y0, x1, y1, cwh[3])

    # Inscribed Arcane Equilateral Triangle inside middle ring (pale cyan chalk)
    c.line(23, 11, 13, 30, gls[5])
    c.line(24, 11, 34, 30, gls[5])
    c.hline(13, 34, 30, cwh[3])

    # --- 3) Four Cardinal Arcane Wand Runes between Outer & Middle Rings ---
    # North Rune (Focus trident/chevron at y=7..9)
    for rx, ry in [(23, 7), (24, 7), (22, 8), (25, 8), (23, 8), (24, 9)]:
        c.px(rx, ry, whi[6])
    # South Rune (Anchor diamond at y=38..40)
    for rx, ry in [(23, 38), (22, 39), (24, 39), (23, 40), (24, 38)]:
        c.px(rx, ry, whi[6])
    # West Rune (Shield sigil at x=7..9)
    for rx, ry in [(7, 23), (8, 22), (8, 24), (9, 23), (7, 24)]:
        c.px(rx, ry, whi[6])
    # East Rune (Projection rune at x=38..40)
    for rx, ry in [(38, 22), (39, 23), (38, 24), (40, 23), (40, 24)]:
        c.px(rx, ry, whi[6])

    # --- 4) Center Stance Ring & Directional Wand-Movement Swish Arrows ---
    c.ring(cx, cy, 4.3, 5.4, cre[5])
    c.px(23, 23, yel[5])
    c.px(24, 24, cre[6])

    # Primary Swish-and-Flick Directional Wand Arc (gold/ivory chalk + crisp arrowhead!)
    swish_pts = [(16, 26), (16, 22), (18, 19), (21, 19), (24, 22), (27, 20), (29, 17), (32, 18)]
    for i in range(len(swish_pts) - 1):
        x0, y0 = swish_pts[i]
        x1, y1 = swish_pts[i + 1]
        c.line(x0, y0, x1, y1, cre[6] if i < 4 else yel[5])
    # Arrowhead at (32, 18) pointing right-down
    c.px(32, 18, whi[6])
    c.px(31, 17, whi[6])
    c.px(30, 19, yel[5])
    c.px(32, 19, whi[6])

    # Counter-rotation subtle cyan chalk guide arrow along lower arc
    c.line(29, 27, 25, 29, gls[6])
    c.line(25, 29, 20, 28, gls[6])
    c.px(20, 27, whi[6])
    c.px(21, 29, gls[5])

    # Two tiny dropped chalk stick stubs resting on edge of stone floor medallion!
    c.hline(35, 36, 36, whi[6])
    c.px(33, 38, yel[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w01-cls-chalkboard", 4, 3, "Class A", make_cls_chalkboard),
    ("wz-w01-cls-prof-desk", 3, 2, "Class A", make_cls_prof_desk),
    ("wz-w01-cls-student-dk", 2, 2, "Class A", make_cls_student_dk),
    ("wz-w01-cls-cage-stand", 2, 2, "Class A", make_cls_cage_stand),
    ("wz-w01-cls-dark-cabinet", 2, 3, "Class A", make_cls_dark_cabinet),
    ("wz-w01-cls-skeleton-md", 3, 3, "Class A", make_cls_skeleton_md),
    ("wz-w01-cls-wand-target", 2, 3, "Class A", make_cls_wand_target),
    ("wz-w01-cls-map-easel", 2, 3, "Class A", make_cls_map_easel),
    ("wz-w01-cls-quill-cart", 2, 2, "Class A", make_cls_quill_cart),
    ("wz-w01-cls-chalk-rune", 3, 3, "Class C", make_cls_chalk_rune),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> dict[str, int]:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    av = len([a for a in alphas if a not in (0, 255)])
    assert av == 0, f"{name}: non-binary alpha {alphas}"

    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"

    pv = 0
    pure_black = 0
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            pure_black += 1
        if rgb not in allowed_rgbs:
            pv += 1
    assert pure_black == 0, f"{name}: pure #000000 pixel!"
    assert pv == 0, f"{name}: {pv} off-palette RGBs!"
    return {
        "opaque_px": int(len(opaque)),
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
    }


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W01 Academy Classrooms & Library - Batch w01_b03 Transfiguration, DADA & Charms (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}

    # Verify against catalog.json batch w01_b03
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = {it["id"]: it for it in cat["batches"]["w01_b03"]["items"]}
    assert len(ITEMS) == len(cat_items) == 10, "Batch count mismatch with catalog.json"

    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        assert item_id in cat_items, f"Unknown id {item_id}"
        cit = cat_items[item_id]
        assert (wt, ht) == (cit["w"], cit["h"]), f"{item_id}: tile size mismatch vs catalog"
        assert fcls == f"Class {cit['formClass']}", f"{item_id}: formClass mismatch vs catalog"

        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong pixel size"
        stats = verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"OK {out_path.name:28s} | {canvas.w:2d}x{canvas.h:2d}px | {fcls} | "
            f"opaque={stats['opaque_px']:4d} | pv={stats['pv']} av={stats['av']} black={stats['pure_black']}"
        )

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} ({PREVIEW_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
