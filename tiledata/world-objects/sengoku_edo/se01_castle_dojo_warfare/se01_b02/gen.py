#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Sengoku/Edo batch se01_b02.

World: sengoku_edo / Category: se01_castle_dojo_warfare / Batch: se01_b02
Title: 사무라이 검술 도장·궁도장·병기창 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic Japanese Sengoku/Edo RPG top-down (distinct top plane + front face, top-left directional light)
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

from objectgen_v2.palette import load_palette, verify_sprite
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sengoku-edo.json"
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. se-w01-doj-rack — 64x48px (4x3, Class A)
# 목검·죽도·나기나타 대형 병기 거치대 — Heavy cedar dojo weapon rack neatly
# lined with wooden bokken, shinai, and naginata.
# ---------------------------------------------------------------------------
def make_doj_rack() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    org = R["orange"]
    red = R["red"]

    # Ground contact shadow across 4-tile cedar rack footprint
    c.rect(4, 43, 59, 45, kur[0])
    c.hline(6, 57, 46, kur[1])

    # --- Heavy Cedar Side Trestle Feet (left x=3..11, right x=52..60, y=37..45) ---
    for px0 in (3, 52):
        c.rect(px0, 37, px0 + 8, 45, dwd[0])
        c.px(px0, 37, None)
        c.px(px0 + 8, 37, None)
        # 3/4 top deck of cedar sleeper foot (y=38..40)
        c.rect(px0 + 1, 38, px0 + 7, 40, flw[4])
        c.hline(px0 + 1, px0 + 7, 38, ced[5])
        c.px(px0 + 1, 39, ced[6])
        # Front cut-grain plinth + forged black-iron corner plates (y=41..44)
        c.rect(px0 + 1, 41, px0 + 7, 44, wod[2])
        c.hline(px0 + 1, px0 + 7, 41, flw[3])
        c.rect(px0 + 1, 42, px0 + 2, 44, kur[1])
        c.rect(px0 + 6, 42, px0 + 7, 44, kur[1])
        c.px(px0 + 1, 42, stl[4])
        c.px(px0 + 6, 42, stl[3])

    # --- Lower Notched Cedar Butt-Trough Beam (x=10..53, y=37..43) ---
    c.rect(10, 37, 53, 43, dwd[0])
    # 3/4 recessed top trough plank where weapon butts seat (y=38..39)
    c.hline(11, 52, 38, ced[5])
    c.hline(11, 52, 39, flw[3])
    # Front cedar apron with wood grain & iron diamond escutcheons (y=40..42)
    c.rect(11, 40, 52, 42, wod[2])
    c.hline(11, 52, 40, flw[3])
    for gx in range(13, 51, 5):
        c.px(gx, 41, wod[3])
        c.px(gx + 1, 41, wod[3])
    for ix in (19, 31, 43):
        c.px(ix, 41, kur[2])
        c.px(ix + 1, 41, stl[4])

    # --- Left & Right Upright Mortised Cedar Posts (x=6..10, x=53..57, y=13..40) ---
    for ux, is_l in ((6, True), (53, False)):
        c.rect(ux, 13, ux + 4, 40, dwd[0])
        # Beveled 3/4 cedar post cap (y=12..15)
        c.rect(ux, 12, ux + 4, 15, dwd[0])
        c.hline(ux + 1, ux + 3, 13, ced[6] if is_l else ced[5])
        c.hline(ux + 1, ux + 3, 14, flw[4])
        # Vertical cedar shaft with natural grain
        c.vline(ux + 1, 16, 39, flw[4] if is_l else flw[3])
        c.vline(ux + 2, 16, 39, flw[3])
        c.vline(ux + 3, 16, 39, wod[2])

    # --- Upper Notched Crossbar with Wedged Through-Tenons (x=4..59, y=20..24) ---
    c.rect(4, 20, 59, 24, dwd[0])
    c.hline(5, 58, 21, ced[5])   # 3/4 top edge
    c.hline(5, 58, 22, flw[4])   # upper front face
    c.hline(5, 58, 23, wod[2])   # lower front face
    # Dark wedged mortise tenon pegs on uprights
    for tx in (7, 8, 55, 56):
        c.px(tx, 22, dwd[1])
    # Iron end-straps on crossbar overhangs
    c.rect(4, 21, 5, 23, kur[2])
    c.rect(58, 21, 59, 23, kur[1])

    def notch(wx: int) -> None:
        c.px(wx, 21, dwd[1])
        c.px(wx + 1, 22, dwd[0])
        c.px(wx, 38, dwd[1])
        c.px(wx + 1, 39, dwd[0])

    # --- Group A: 3 Wooden Bokken Practice Swords (x=12..23) ---
    # 1) Red-oak bokken (x=13..14, y=10..39) with slight katana sori curve near tip
    notch(13)
    for by in range(10, 29):
        sx = 12 if by < 14 else 13
        c.px(sx - 1, by, dwd[0])
        c.px(sx, by, cha[6] if by < 20 else cha[5])
        c.px(sx + 1, by, cha[4])
        c.px(sx + 2, by, dwd[0])
    c.px(12, 9, dwd[0])
    # Leather tsuba & red-oak tsuka grip (y=29..39)
    c.hline(12, 15, 29, kur[1])
    c.px(13, 29, kur[3])
    c.rect(12, 30, 15, 39, dwd[0])
    c.vline(13, 30, 38, cha[5])
    c.vline(14, 30, 38, cha[3])

    # 2) Pale white-oak (shirakashi) bokken (x=17..18, y=10..39)
    notch(17)
    for by in range(10, 29):
        sx = 16 if by < 14 else 17
        c.px(sx - 1, by, dwd[0])
        c.px(sx, by, yel[5] if by < 20 else yel[4])
        c.px(sx + 1, by, yel[3])
        c.px(sx + 2, by, dwd[0])
    c.px(16, 9, dwd[0])
    c.hline(16, 19, 29, dwd[1])
    c.px(17, 29, cha[4])
    c.rect(16, 30, 19, 39, dwd[0])
    c.vline(17, 30, 38, yel[4])
    c.vline(18, 30, 38, yel[2])

    # 3) Heavy wide Suburito red-oak swing-training bokken (x=21..23, y=8..39)
    notch(21)
    for by in range(8, 29):
        sx = 20 if by < 13 else 21
        c.px(sx - 1, by, dwd[0])
        c.px(sx, by, aka[6] if by < 18 else aka[5])
        c.px(sx + 1, by, aka[4])
        c.px(sx + 2, by, aka[2])
        c.px(sx + 3, by, dwd[0])
    c.hline(20, 21, 7, dwd[0])
    c.rect(20, 29, 23, 39, dwd[0])
    c.vline(21, 29, 38, aka[5])
    c.vline(22, 29, 38, aka[3])

    # --- Group B: 3 Split-Bamboo Shinai Kendo Swords (x=26..38) ---
    for s_idx, sx in enumerate((26, 31, 36)):
        notch(sx)
        # White deerskin sakigawa tip cap (y=8..10)
        c.rect(sx - 1, 8, sx + 2, 10, dwd[1])
        c.vline(sx, 8, 10, whi[6])
        c.vline(sx + 1, 8, 10, crm[4])
        # 4-slat golden bamboo stave bundle (y=11..27)
        for by in range(11, 28):
            c.px(sx - 1, by, dwd[0])
            c.px(sx, by, yel[4] if by % 4 != 0 else yel[5])
            c.px(sx + 1, by, yel[3] if by % 4 != 0 else cha[4])  # bamboo node/slat seam
            c.px(sx + 2, by, dwd[0])
        # Nakayui leather mid-strap (y=16..17)
        c.px(sx, 16, whi[6] if s_idx != 1 else red[4])
        c.px(sx + 1, 16, crm[4] if s_idx != 1 else red[2])
        # Circular rawhide tsuba handguard (y=28..29)
        c.hline(sx - 2, sx + 3, 28, dwd[0])
        c.hline(sx - 1, sx + 2, 28, cha[6])
        c.hline(sx - 1, sx + 2, 29, cha[4])
        # Long white deerskin tsukagawa two-handed grip (y=30..39)
        c.rect(sx - 1, 30, sx + 2, 39, dwd[0])
        for gy in range(30, 39):
            c.px(sx, gy, whi[6] if gy % 2 == 0 else crm[5])
            c.px(sx + 1, gy, crm[4] if gy % 2 == 0 else crm[3])

    # --- Group C: Tall Samurai Polearms — Naginata & Dojo Yari (x=41..51) ---
    # 7) Naginata (x=42..44, curved steel pole-sword, y=2..39)
    notch(43)
    # Black-lacquered oak shaft (y=15..39) with gold kanagu rings
    c.rect(42, 15, 44, 39, kur[0])
    c.vline(43, 15, 38, dwd[3])
    for ry in (16, 25, 37):
        c.px(43, ry, org[5])
    # Sweeping single-edged curved Naginata steel blade (y=2..14, curving left near tip)
    for by in range(2, 15):
        bx = 41 if by < 6 else (42 if by < 10 else 43)
        c.px(bx - 1, by, stl[0])
        c.px(bx, by, cwh[5])      # keen curved cutting edge on left
        c.px(bx + 1, by, stl[4])  # fuller / spine on right
        c.px(bx + 2, by, stl[0])
    c.px(41, 1, stl[0])
    c.hline(42, 44, 14, org[5])   # brass habaki blade collar

    # 8) Samurai Su-Yari Spear with crimson cord & tassel (x=48..50, y=3..39)
    notch(49)
    # Polished honey-oak spear shaft (y=13..39)
    c.rect(48, 13, 50, 39, dwd[0])
    c.vline(49, 13, 38, cha[5])
    # Crimson dojo grip cord wrap (y=25..29)
    for wy in range(25, 30):
        c.px(49, wy, red[3] if wy % 2 == 0 else red[2])
    # Symmetrical forged steel yari spearhead (y=3..12)
    c.vline(49, 2, 12, stl[0])
    c.rect(48, 5, 50, 11, stl[1])
    c.vline(49, 3, 11, cwh[5])
    c.vline(48, 6, 10, stl[5])
    c.vline(50, 6, 10, stl[3])
    # Brass ferrule + crimson horsehair tassel (y=12..14)
    c.px(49, 12, org[5])
    c.px(47, 13, red[4])
    c.px(48, 13, red[3])
    c.px(47, 14, red[2])

    return c


# ---------------------------------------------------------------------------
# 2. se-w01-doj-kendo — 48x48px (3x3, Class A)
# 검술 방호구(면·갑·수) 보관 목재 선반 — Timber dojo shelf neatly displaying
# indigo-laced bamboo practice armor sets.
# ---------------------------------------------------------------------------
def make_doj_kendo() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    nav = R["navy"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    whi = R["white"]
    org = R["orange"]
    red = R["red"]

    # Ground contact shadow
    c.rect(4, 44, 44, 45, kur[0])
    c.hline(6, 42, 46, kur[1])

    # --- Heavy Cedar 2x2 Bogu Cabinet Shell (x=3..44, y=4..45) ---
    c.rect(3, 4, 44, 43, dwd[0])
    c.px(3, 4, None)
    c.px(44, 4, None)
    # Left & right sturdy block feet (y=43..45)
    for fx in (4, 39):
        c.rect(fx, 43, fx + 4, 45, dwd[0])
        c.rect(fx + 1, 43, fx + 3, 44, wod[2])

    # 3/4 Top Plank Deck of Cabinet (y=5..9) — distinct visible top plane!
    c.rect(4, 5, 43, 8, flw[4])
    c.hline(4, 43, 5, ced[6])
    c.vline(4, 5, 8, ced[5])
    c.hline(4, 43, 7, wod[3])     # horizontal top plank seam
    c.hline(4, 43, 8, flw[5])
    # Top props resting on shelf roof: folded indigo tenugui towel (left) & maintenance oil box (right)
    c.rect(8, 3, 17, 7, nav[0])
    c.rect(9, 4, 16, 5, nav[4])   # 3/4 top of folded indigo tenugui
    c.hline(9, 16, 6, nav[2])     # front fold
    c.px(12, 4, whi[6])           # white dojo kamon dot on towel
    c.px(13, 4, whi[5])
    c.rect(32, 3, 39, 7, dwd[0])
    c.rect(33, 4, 38, 5, cha[6])  # hinoki wax/tsuba box top
    c.hline(33, 38, 6, cha[4])

    # Front upper fascia rail (y=9..10)
    c.hline(4, 43, 9, flw[3])
    c.hline(4, 43, 10, wod[2])

    # Side cabinet walls (x=4..5, x=42..43), center partition (x=23..24), middle & bottom shelves
    c.rect(4, 11, 5, 42, flw[3])
    c.vline(5, 11, 42, wod[2])
    c.rect(42, 11, 43, 42, wod[2])
    c.vline(43, 11, 42, wod[1])

    # Slatted dark cedar interior back panel inside cubbies (x=6..41, y=11..40)
    for y in range(11, 41):
        for x in range(6, 42):
            c.px(x, y, dwd[2] if x % 4 != 0 else dwd[1])
    # Cast shadow under upper fascia & middle shelf
    c.hline(6, 41, 11, dwd[0])

    # Central vertical timber divider (x=23..24, y=11..40)
    c.vline(23, 11, 40, flw[3])
    c.vline(24, 11, 40, wod[1])

    # Middle shelf plank (y=24..26) & bottom plinth rail (y=40..42)
    for sy in (24, 40):
        c.hline(4, 43, sy, ced[4])      # 3/4 shelf lip
        c.hline(4, 43, sy + 1, flw[3])  # front edge
        c.hline(4, 43, sy + 2, dwd[0] if sy == 24 else wod[1])
    c.hline(6, 22, 27, dwd[0])
    c.hline(25, 41, 27, dwd[0])

    # --- Upper Cubbies (y=12..23): Two Indigo-Quilted Kendo Men (면) Helmets ---
    for cx0, trim_col in ((14, red[3]), (33, org[4])):
        # Draped indigo mendare shoulder flaps (x=cx0-5..cx0+5, y=14..23)
        c.rect(cx0 - 5, 15, cx0 + 5, 23, nav[0])
        c.rect(cx0 - 4, 13, cx0 + 4, 22, nav[2])
        c.hline(cx0 - 3, cx0 + 3, 12, nav[0])
        c.hline(cx0 - 3, cx0 + 2, 13, nav[4])  # top-left quilted dome highlight
        # Left & right shoulder wing quilting ribs + decorative corner stitching
        for fy in range(16, 23):
            c.px(cx0 - 4, fy, nav[4] if fy % 2 == 0 else nav[3])
            c.px(cx0 - 3, fy, nav[3])
            c.px(cx0 + 3, fy, nav[2])
            c.px(cx0 + 4, fy, nav[1])
        c.px(cx0 - 4, 22, trim_col)
        c.px(cx0 + 4, 22, trim_col)
        # Dark interior cavity & polished steel Mengane face grille (x=cx0-2..cx0+2, y=14..20)
        c.rect(cx0 - 2, 14, cx0 + 2, 20, kur[0])
        for gy in (15, 17, 19):
            c.hline(cx0 - 2, cx0 + 2, gy, stl[4])
            c.px(cx0 - 1, gy, cwh[5])  # bright specular bar gleam
        c.vline(cx0, 14, 20, stl[5])   # central vertical mengane bar
        # Throat protector flap (tsuki-dare, y=21..22)
        c.hline(cx0 - 1, cx0 + 1, 21, aka[2])
        c.px(cx0, 21, trim_col)

    # --- Lower Cubbies (y=28..39): Lacquered Do (갑) Breastplates + Kote (수) Gauntlets ---
    for idx_b, (cx0, is_crimson) in enumerate(((14, False), (33, True))):
        # Underlying indigo Tare waist guard apron resting on shelf floor (y=37..39)
        c.rect(cx0 - 6, 37, cx0 + 6, 39, nav[0])
        c.hline(cx0 - 5, cx0 + 5, 38, nav[2])
        for tx in (cx0 - 4, cx0, cx0 + 4):
            c.px(tx, 38, nav[3])

        # Curved Lacquered Bamboo Do Breastplate (x=cx0-4..cx0+4, y=28..38)
        c.rect(cx0 - 4, 29, cx0 + 4, 38, kur[0])
        # Embroidered upper Mune chest bib (y=28..31)
        c.rect(cx0 - 3, 28, cx0 + 3, 31, nav[1])
        c.px(cx0 - 2, 29, org[4] if not is_crimson else red[3])
        c.px(cx0 + 2, 29, org[4] if not is_crimson else red[3])
        c.hline(cx0 - 1, cx0 + 1, 30, nav[3])
        # Glossy curved Do belly (black kuro-urushi on left set, deep crimson tame-urushi on right set)
        for dy in range(32, 38):
            if not is_crimson:
                c.px(cx0 - 3, dy, kur[3])
                c.px(cx0 - 2, dy, stl[5])  # crisp lacquer reflection highlight!
                c.px(cx0 - 1, dy, kur[3])
                c.px(cx0, dy, kur[2])
                c.px(cx0 + 1, dy, kur[1])
                c.px(cx0 + 2, dy, kur[1])
                c.px(cx0 + 3, dy, kur[2])
            else:
                c.px(cx0 - 3, dy, aka[3])
                c.px(cx0 - 2, dy, red[4])  # rich crimson lacquer reflection!
                c.px(cx0 - 1, dy, aka[3])
                c.px(cx0, dy, aka[2])
                c.px(cx0 + 1, dy, aka[1])
                c.px(cx0 + 2, dy, aka[1])
                c.px(cx0 + 3, dy, aka[2])

        # Paired Kote Padded Indigo Gauntlets flanking the Do (left & right corners of cubby)
        for kx in (cx0 - 6, cx0 + 4):
            c.rect(kx, 34, kx + 2, 39, nav[0])
            c.px(kx + 1, 35, nav[4])   # indigo wrist cuff
            c.px(kx + 1, 36, nav[3])
            c.px(kx + 1, 37, crm[5])   # pale deerskin kote palm
            c.px(kx + 1, 38, crm[4])

    return c


# ---------------------------------------------------------------------------
# 3. se-w01-doj-maki — 32x48px (2x3, Class A)
# 타격 수련용 짚 감은 마키와라 기둥 — Sturdy upright timber strike post
# wrapped tightly in golden braided rice straw.
# ---------------------------------------------------------------------------
def make_doj_maki() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    crm = R["cream"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]

    # Ground contact shadow
    c.ellipse(16.0, 43.5, 12.2, 2.8, kur[0])
    c.hline(6, 25, 45, kur[1])

    # --- Heavy Cross-Mortised Dojo Floor Collar Base (x=5..26, y=36..44) ---
    c.rect(5, 36, 26, 44, dwd[0])
    c.px(5, 36, None)
    c.px(26, 36, None)
    # 3/4 Top plane of base timber plate (y=37..40)
    c.rect(6, 37, 25, 40, flw[4])
    c.hline(6, 25, 37, ced[5])
    c.vline(6, 37, 40, ced[5])
    c.hline(6, 25, 40, flw[3])
    # Front timber face of base plate (y=41..43)
    c.rect(6, 41, 25, 43, wod[2])
    c.hline(6, 25, 41, flw[3])
    # Forged black-iron corner anchor brackets & bolts
    for bx in (6, 23):
        c.rect(bx, 38, bx + 2, 39, kur[2])
        c.px(bx + 1, 38, stl[5])
        c.rect(bx, 41, bx + 2, 43, kur[1])
        c.px(bx + 1, 42, stl[4])

    # Diagonal Wooden Mortise Knee-Braces clamping the post (x=8..11, x=20..23, y=32..39)
    for side in (-1, 1):
        for step in range(6):
            bx = (11 - step // 2) if side < 0 else (20 + step // 2)
            by = 33 + step
            c.px(bx - 1 if side < 0 else bx + 1, by, dwd[0])
            c.px(bx, by, flw[4] if side < 0 else wod[2])

    # --- Upright Hardwood Striking Post (x=11..20, y=4..40) ---
    c.rect(11, 5, 20, 40, dwd[0])
    for y in range(6, 40):
        c.px(11, y, dwd[0])
        c.px(12, y, cha[5])
        c.px(13, y, cha[6])   # top-left timber grain highlight
        c.px(14, y, cha[5])
        c.px(15, y, cha[4])
        c.px(16, y, cha[4])
        c.px(17, y, cha[3])
        c.px(18, y, wod[2])
        c.px(19, y, wod[3])
        c.px(20, y, dwd[0])
        if (y % 5) == 1:
            c.px(15, y, cha[3])

    # 3/4 Chamfered Square Top End-Grain Face of Post (x=11..20, y=3..6)
    c.rect(12, 3, 19, 6, dwd[0])
    c.rect(12, 4, 19, 5, ced[5])
    c.hline(12, 17, 4, ced[6])
    c.px(15, 5, cha[5])
    c.px(16, 5, cha[4])

    # Cast shadow directly beneath bulging straw makiwara wrap onto lower post
    c.hline(12, 19, 29, dwd[1])

    # --- Plump Coiled Golden Rice-Straw Makiwara Striking Pad (x=9..22, y=9..28) ---
    # Top & bottom black-dyed hemp lashing collars (y=9..10 and y=27..28)
    for cy_tie in (9, 27):
        c.rect(10, cy_tie, 21, cy_tie + 1, kur[0])
        c.hline(11, 20, cy_tie, kur[3])
        c.px(12, cy_tie, stl[4])
        c.px(13, cy_tie, kur[4])
        c.hline(11, 20, cy_tie + 1, kur[1])

    # 8 thick horizontal braided rice-straw rope coils (y=11..26, bulging out to x=9..22)
    for y in range(11, 27):
        coil_idx = (y - 11) // 2
        is_upper_row = ((y - 11) % 2) == 0
        c.px(9, y, dwd[0])
        c.px(22, y, dwd[0])
        for x in range(10, 22):
            twist = ((x + coil_idx) % 3) == 0
            if not is_upper_row and x in (10, 21):
                col = cha[3]
            elif not is_upper_row and (x + coil_idx) % 2 == 0:
                # Crisp inter-coil straw rope furrow
                col = yel[2] if x < 16 else yel[1]
            else:
                if x <= 11:
                    col = yel[4] if twist else cha[6]
                elif x <= 14:
                    col = yel[5] if not twist else cha[7]  # sunlit golden straw braid!
                elif x <= 17:
                    col = yel[4] if not twist else yel[3]
                elif x <= 19:
                    col = cha[5] if not twist else yel[2]
                else:
                    col = yel[1]
            c.px(x, y, col)

    # Subtle paler scuffed impact zone in center of strike pad (x=13..17, y=16..20)
    for sy in (16, 18, 20):
        c.px(14, sy, crm[5])
        c.px(15, sy, yel[5])
        c.px(16, sy, crm[4])

    # Traditional crimson dojo target-height marker cord tied at y=14
    c.hline(10, 21, 14, red[1])
    c.hline(11, 19, 14, red[3])
    c.px(12, 14, red[4])
    c.px(13, 14, red[4])

    return c


# ---------------------------------------------------------------------------
# 4. se-w01-doj-targ — 32x48px (2x3, Class A)
# 일본 궁도(유미) 원형 짚 과녁·화살 — Traditional black-and-white concentric
# kyudo archery target mounted on a banked mound.
# ---------------------------------------------------------------------------
def make_doj_targ() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    soi = R["soil"]
    ear = R["earth"]
    kaw = R["kawara"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]

    # Ground contact shadow
    c.rect(2, 44, 29, 45, kur[0])
    c.hline(4, 27, 46, kur[1])

    # --- Kyudo Azuchi (안토) Banked Earthen Target Mound + Kawara Rain Hood ---
    # 1) Pitched Kawara-tile protective top eaves hood over the mound (x=2..29, y=4..11)
    c.rect(2, 5, 29, 10, kaw[0])
    c.px(2, 5, None)
    c.px(29, 5, None)
    # 3/4 Top ridge tile & sloped kawara courses (y=5..8)
    c.hline(4, 27, 5, kaw[6])  # lit ridge roll
    for rx in range(3, 29):
        rib = (rx % 4) == 0
        c.px(rx, 6, kaw[5] if rib else kaw[4])
        c.px(rx, 7, kaw[4] if rib else kaw[3])
        c.px(rx, 8, kaw[3] if rib else kaw[2])
    # Cedar eaves fascia beam under tile hood (y=9..10)
    c.hline(3, 28, 9, cha[5])
    c.hline(3, 28, 10, wod[2])

    # 2) Sloped damp dark-earth Azuchi sandbank body (x=3..28, y=11..39)
    c.rect(3, 11, 28, 39, dwd[0])
    c.hline(4, 27, 11, soi[0])  # eaves overhang shadow
    for y in range(12, 39):
        for x in range(4, 28):
            # Top-left to bottom-right earthen bank shading + subtle rake grain
            g = ((x * 3 + y * 5) % 9) == 0
            if x + y < 32:
                col = ear[2] if not g else ear[3]
            elif x + y < 46:
                col = soi[3] if not g else ear[1]
            else:
                col = soi[2] if not g else soi[1]
            c.px(x, y, col)
    # Cedar side retaining cheek planks framing the earth bank (x=3..4, x=27..28)
    c.vline(4, 11, 39, flw[3])
    c.vline(27, 11, 39, wod[1])

    # 3) Front Low Hinoki Retaining Curb Sill Beam (x=2..29, y=39..44)
    c.rect(2, 39, 29, 44, dwd[0])
    c.hline(3, 28, 40, ced[5])  # 3/4 top lip of retaining beam
    c.rect(3, 41, 28, 43, flw[3])
    c.hline(3, 28, 43, wod[2])
    for sx in (6, 15, 25):
        c.rect(sx, 40, sx + 1, 43, kur[1])
        c.px(sx, 41, stl[4])

    # --- Concentric Black-and-White Kyudo Kasumi-Mato Target (cx=16.5, cy=25.5) ---
    # Cast shadow of cylindrical straw mato onto the earth slope down-right
    c.ellipse(17.8, 27.0, 8.6, 9.0, soi[0])
    # 3/4 Golden woven-straw target drum cylinder edge visible on upper-left rim
    c.ellipse(15.3, 24.8, 8.5, 8.8, dwd[0])
    c.ellipse(15.5, 25.0, 7.6, 7.9, yel[4])
    c.ellipse(15.2, 24.7, 7.3, 7.6, yel[5])

    # Crisp Paper Kasumi-Mato Concentric Rings (cx=16.5, cy=25.8, rx=7.5, ry=7.8)
    cx, cy = 16.5, 25.8
    for y in range(17, 35):
        for x in range(8, 26):
            dx = (x - cx) / 7.5
            dy = (y - cy) / 7.8
            r = math.hypot(dx, dy)
            if r <= 1.03:
                lit = (dx + dy) < 0.15
                if r > 0.90:
                    col = kur[0]
                elif r > 0.78:
                    col = kur[1] if lit else kur[0]     # outer black ring
                elif r > 0.54:
                    col = whi[6] if lit else crm[5]     # wide outer white ring
                elif r > 0.37:
                    col = kur[1] if lit else kur[0]     # inner black ring
                elif r > 0.20:
                    col = whi[6] if lit else crm[5]     # inner white ring
                else:
                    col = kur[0]                        # center black bullseye
                c.px(x, y, col)

    # --- Two Piercing Feathered Bamboo Ya (화살) embedded in the bullseye ---
    # Arrow 1: bullseye hit (16, 26) -> nock (4, 19)
    c.line(16, 27, 7, 22, kur[2])   # subtle drop shadow on target/mound
    c.line(16, 26, 4, 19, cha[6])
    c.px(16, 26, kur[0])            # puncture hole
    c.px(10, 22, yel[5])
    # White & scarlet hawk-feather fletching at nock end (x=4..7, y=18..21)
    c.line(4, 18, 7, 19, whi[6])
    c.line(4, 20, 7, 21, crm[4])
    c.px(4, 19, red[3])

    # Arrow 2: inner-ring hit (18, 24) -> nock (6, 16)
    c.line(18, 25, 9, 19, kur[2])
    c.line(18, 24, 6, 16, yel[4])
    c.px(18, 24, kur[0])
    c.line(6, 15, 9, 16, whi[6])
    c.line(6, 17, 9, 18, red[4])
    c.px(6, 16, red[3])

    return c


# ---------------------------------------------------------------------------
# 5. se-w01-doj-bow — 32x48px (2x3, Class A)
# 장궁(유미)·화살통(에비라) 세로 거치대 — Slender lacquered archery stand
# holding tall asymmetric Japanese yumi bows and quivers.
# ---------------------------------------------------------------------------
def make_doj_bow() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    mid = R["midori"]
    kin = R["kinari"]
    whi = R["white"]
    crm = R["cream"]
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]
    red = R["red"]
    nav = R["navy"]

    # Ground contact shadow
    c.rect(3, 44, 28, 45, kur[0])
    c.hline(5, 26, 46, kur[1])

    # --- Black-Lacquered 3/4 Yumi-Tate Archery Stand Base & Frame (x=3..28, y=18..44) ---
    c.rect(3, 36, 28, 44, kur[0])
    c.px(3, 36, None)
    c.px(28, 36, None)
    # 3/4 Top lacquered rim + recessed green tatami bottom pad (y=37..40)
    c.frame(4, 37, 27, 40, kur[3])
    c.hline(4, 27, 37, kur[4])
    c.rect(5, 38, 26, 39, mid[4])
    c.hline(5, 18, 38, mid[5])
    # Glossy black-lacquered front apron with gold brass corners & kamon crest (y=41..43)
    c.rect(4, 41, 27, 43, kur[1])
    c.hline(4, 27, 41, kur[2])
    c.px(4, 41, org[5])
    c.px(27, 41, org[4])
    c.rect(15, 41, 16, 42, org[5])  # golden clan crest on front apron

    # Slender glossy black-lacquered upright posts (x=5..6, x=25..26, y=18..37)
    for px0, is_l in ((5, True), (25, False)):
        c.rect(px0, 18, px0 + 1, 37, kur[0])
        c.vline(px0, 19, 36, kur[4] if is_l else kur[3])
        c.px(px0, 17, org[5])       # brass post finial
        c.px(px0 + 1, 17, org[3])

    # Upper notched lacquered cross-rail (x=4..27, y=20..22)
    c.rect(4, 20, 27, 22, kur[0])
    c.hline(5, 26, 20, kur[4])      # 3/4 top edge
    c.hline(5, 26, 21, aka[4])      # vermilion lacquer inner accent line

    # --- Two Tall Asymmetric Japanese Yumi Bows (left & center, y=2..39) ---
    # Authentic Japanese Yumi curve: tall sweeping upper limb, nigiri grip ~1/3 from bottom (y=28..31)
    def draw_yumi(x_str: int, limb_hi: RGBA, limb_lo: RGBA, grip_col: RGBA) -> None:
        # Taut vertical hemp tsuru bowstring first (behind/beside limb)
        c.vline(x_str, 3, 38, kin[4])
        for y in range(2, 40):
            # Characteristic asymmetric Japanese Yumi S-arch profile relative to string x_str
            if y <= 4:
                dx = 0 if y == 2 else -1
            elif y <= 11:
                dx = -3
            elif y <= 19:
                dx = -4
            elif y <= 26:
                dx = -3
            elif y <= 32:
                dx = -2  # nigiri grip section (1/3 from bottom!)
            elif y <= 36:
                dx = -2
            else:
                dx = -1 if y == 37 else 0
            bx = x_str + dx
            c.px(bx - 1, y, dwd[0])
            c.px(bx + 1, y, dwd[0] if bx + 1 != x_str else kin[4])
            if 28 <= y <= 31:
                # Wrapped leather nigiri grip + rattan bands
                c.px(bx, y, yel[5] if y in (28, 31) else grip_col)
            elif y in (3, 14, 38):
                # Rattan / brass collar wraps (tohmaki / yahazu)
                c.px(bx, y, org[5])
            else:
                c.px(bx, y, limb_hi if y < 24 else limb_lo)

    # Bow 1 (left, x_str=11): Natural smoked-bamboo Higo-yumi with crimson leather grip
    draw_yumi(11, yel[5], cha[5], red[4])
    # Bow 2 (center, x_str=17): Noble vermilion-lacquered Nuri-yumi with indigo grip
    draw_yumi(17, aka[6], aka[4], nav[4])

    # --- Samurai Ebira / Yazutsu Lacquered Box Quiver + Feathered Arrows (x=19..25, y=10..39) ---
    # Feathered bamboo arrows fanning above the quiver mouth (y=10..24)
    arrow_specs = [(20, 11), (22, 10), (24, 12)]
    for ax, ay_top in arrow_specs:
        c.vline(ax, ay_top + 4, 25, yel[4])
        c.vline(ax + 1, ay_top + 4, 25, dwd[0])
        # Barred white-and-crimson hawk-feather fletching at top
        c.px(ax - 1, ay_top + 1, whi[6])
        c.px(ax, ay_top, red[4])
        c.px(ax, ay_top + 1, whi[6])
        c.px(ax + 1, ay_top + 1, crm[4])
        c.px(ax - 1, ay_top + 2, kur[2])
        c.px(ax, ay_top + 2, whi[5])
        c.px(ax + 1, ay_top + 2, red[3])
        c.px(ax, ay_top + 3, whi[6])

    # Black-lacquered & braided-rattan samurai Ebira box quiver (x=19..25, y=24..39)
    c.rect(19, 24, 25, 39, kur[0])
    # 3/4 Open quiver mouth rim (y=24..25)
    c.hline(20, 24, 24, kur[4])
    c.hline(20, 24, 25, aka[3])
    # Woven golden rattan front panel framed in black lacquer (y=26..38)
    for qy in range(26, 39):
        c.px(20, qy, kur[3])
        for qx in range(21, 24):
            c.px(qx, qy, cha[6] if (qx + qy) % 2 == 0 else cha[4])
        c.px(24, qy, kur[1])
    # Decorative crimson silk tying cord & bow knot across quiver waist (y=31..33)
    c.hline(19, 25, 31, red[3])
    c.px(21, 31, red[4])
    c.px(22, 32, red[4])
    c.px(21, 33, red[2])
    c.px(23, 33, red[2])

    return c


# ---------------------------------------------------------------------------
# 6. se-w01-doj-shrn — 48x32px (3x2, Class A)
# 도장 정면 가미다나(신단)·시메나와 — Miniature unpainted cypress dojo shrine
# shelf hung with braided straw rope and zigzag paper.
# ---------------------------------------------------------------------------
def make_doj_shrn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    fol = R["foliage"]
    grn = R["green"]
    org = R["orange"]
    kur = R["kuro"]

    # --- Upper Unpainted Hinoki Cloud-Lintel Bar (x=2..45, y=1..5) ---
    c.rect(2, 1, 45, 5, wod[1])
    c.hline(3, 44, 2, yel[5])      # 3/4 top unpainted hinoki edge
    c.hline(3, 44, 3, ced[6])      # bright front face
    c.hline(3, 44, 4, ced[4])

    # --- Tapered Golden Braided Shimenawa Rope (x=4..43, y=4..9) ---
    for x in range(4, 44):
        # Tapered thickness: thicker 4px twisted belly in center, 2px at ends
        dist = abs(x - 23.5) / 20.0
        y_top = 5
        y_bot = 8 if dist < 0.45 else (7 if dist < 0.78 else 6)
        c.px(x, y_top - 1, wod[2])
        c.px(x, y_bot + 1, wod[1])
        for y in range(y_top, y_bot + 1):
            braid = ((x + y) % 3) == 0
            if y == y_top:
                col = yel[5] if not braid else cha[7]
            elif y == y_bot:
                col = yel[2] if not braid else cha[4]
            else:
                col = yel[4] if not braid else cha[6]
            c.px(x, y, col)

    # 4 Crisp White Zigzag Paper Shide (시데) Lightning Streamers hanging from Shimenawa
    for sx in (10, 17, 30, 37):
        # Stepped lightning-fold silhouette
        c.rect(sx, 7, sx + 1, 8, whi[6])
        c.rect(sx - 1, 9, sx, 10, cwh[4])
        c.px(sx - 1, 9, whi[6])
        c.rect(sx, 11, sx + 1, 12, whi[6])
        c.px(sx + 1, 12, cwh[4])
        c.px(sx - 1, 13, whi[6])
        c.px(sx, 13, cwh[3])

    # --- Cantilevered 3/4 Hinoki Offering Shelf (tana-ita, x=3..44, y=18..25) ---
    # Left & right carved triangular cypress wall-corbel brackets beneath shelf (y=25..30)
    for bx0 in (8, 36):
        for dy in range(6):
            w_b = max(1, 3 - dy // 2)
            c.hline(bx0 - 1, bx0 + w_b + 1, 25 + dy, wod[1])
            c.hline(bx0, bx0 + w_b, 25 + dy, ced[5] if dy > 1 else ced[3])

    c.rect(3, 18, 44, 25, wod[1])
    c.px(3, 18, None)
    c.px(44, 18, None)
    # 3/4 Unpainted Pale Cypress Shelf Top Deck (y=19..22)
    c.rect(4, 19, 43, 22, ced[5])
    c.hline(4, 43, 19, yel[5])
    c.hline(4, 32, 20, ced[6])
    # Front beveled cypress shelf molding (y=23..24)
    c.hline(4, 43, 23, yel[4])
    c.hline(4, 43, 24, ced[3])

    # --- Central Miniature Shinto Shrine Palace (Miya-gata, x=17..30, y=6..21) ---
    # Crossed golden cypress Chigi roof finials (y=5..7)
    c.line(18, 5, 20, 7, yel[5])
    c.line(29, 5, 27, 7, yel[5])
    # Pitched hinoki-bark gabled shrine roof + 3 Katsuogi ridge billets (x=16..31, y=7..12)
    c.hline(18, 29, 7, wod[1])
    for kx in (20, 23, 27):
        c.rect(kx, 6, kx + 1, 7, yel[5])  # katsuogi ridge logs
    for ry in range(8, 12):
        pad = 11 - ry
        c.hline(16 + pad, 31 - pad, ry, wod[1])
        c.hline(17 + pad, 30 - pad, ry, cha[7] if ry <= 9 else cha[6])
        c.px(30 - pad, ry, cha[4])
    # Miniature cypress sanctuary body, lattice doors & brass fittings (x=19..28, y=12..21)
    c.rect(19, 12, 28, 21, wod[1])
    c.rect(20, 12, 27, 20, ced[5])
    c.vline(20, 12, 20, yel[5])
    # Double miniature sanctuary doors (x=22..25, y=13..19)
    c.rect(22, 13, 25, 19, wod[2])
    c.vline(22, 13, 19, cha[6])
    c.vline(23, 13, 19, cha[5])
    c.vline(24, 13, 19, wod[2])
    c.vline(25, 13, 19, cha[5])
    c.px(22, 15, org[5])
    c.px(25, 15, org[5])
    # Sacred miniature circular Shinkyo mirror on stand in front of shrine doors (x=23..24, y=17..20)
    c.rect(23, 17, 24, 18, cwh[5])
    c.px(23, 17, whi[6])
    c.hline(22, 25, 19, org[5])
    c.hline(18, 29, 21, ced[4])  # miniature shrine veranda base

    # --- Flanking White Porcelain Sakaki Vases + Evergreen Sprigs & Sake Flasks ---
    for vx, is_l in ((7, True), (39, False)):
        # Clustered green Sakaki evergreen leaves (2-3px tufts, never round blobs)
        leaves = [
            (vx, 12, fol[5]), (vx - 1, 13, fol[4]), (vx + 1, 13, grn[4]),
            (vx - 2, 14, fol[3]), (vx, 14, grn[4]), (vx + 2, 14, fol[2]),
            (vx - 1, 15, fol[4]), (vx + 1, 15, fol[2]), (vx, 11, grn[5]),
        ]
        for lx, ly, lcol in leaves:
            c.px(lx, ly, lcol)
        # White porcelain Sakaki vase on shelf (y=16..21)
        c.rect(vx - 1, 16, vx + 1, 21, cwh[1])
        c.vline(vx - 1 if is_l else vx, 16, 20, whi[6])
        c.vline(vx if is_l else vx + 1, 16, 20, cwh[4])
        c.px(vx, 21, ced[3])

    # Pair of white ceramic Heishi sake flasks with white paper stoppers (x=13..14, x=33..34)
    for hx in (13, 33):
        c.px(hx, 15, whi[6])
        c.px(hx + 1, 15, cwh[4])
        c.rect(hx, 17, hx + 1, 20, whi[6])
        c.px(hx + 1, 18, crm[4])
        c.px(hx + 1, 19, crm[4])
        c.hline(hx, hx + 1, 21, ced[3])

    return c


# ---------------------------------------------------------------------------
# 7. se-w01-doj-drum — 48x48px (3x3, Class A)
# 대련 개시 대형 와다이코 북·거치대 — Taut hide-headed wooden taiko dojo drum
# mounted angled on a dark timber frame.
# ---------------------------------------------------------------------------
def make_doj_drum() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]

    # Ground contact shadow
    c.ellipse(24.0, 43.5, 18.0, 3.0, kur[0])
    c.hline(9, 39, 46, kur[1])

    # --- Dark Zelkova Naname-Dai Angled Taiko Timber Stand (x=8..41, y=26..45) ---
    # Back legs & stretcher rail (drawn behind barrel first)
    c.rect(14, 27, 17, 41, dwd[0])
    c.vline(15, 28, 40, dwd[3])
    c.rect(35, 26, 38, 42, dwd[0])
    c.vline(36, 27, 41, dwd[4])
    c.vline(37, 27, 41, dwd[2])
    c.rect(16, 36, 36, 38, dwd[0])
    c.hline(17, 35, 37, dwd[3])

    # --- Convex Keyaki (Zelkova) Wood Barrel Body (sweeping back-right from face to rear) ---
    # Slices from rear cap (t=1.0 at cx=30.0, cy=18.5) forward to front hide head (t=0.0 at cx=19.5, cy=21.5)
    for step in range(24, -1, -1):
        t = step / 24.0
        scx = 19.5 + t * 10.5
        scy = 21.5 - t * 3.0
        bulge = 1.0 + 0.16 * math.sin(t * math.pi)  # authentic convex taiko barrel belly!
        srx = (9.6 - t * 0.7) * bulge
        sry = (10.8 - t * 0.7) * bulge

        x0 = max(0, int(scx - srx - 1))
        x1 = min(47, int(scx + srx + 1))
        y0 = max(0, int(scy - sry - 1))
        y1 = min(47, int(scy + sry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - scx) / srx
                dy = (y - scy) / sry
                r2 = dx * dx + dy * dy
                if r2 <= 1.0:
                    if r2 > 0.85:
                        col = dwd[0]
                    else:
                        # Rich reddish-chestnut zelkova stave shading with top-left light + stave seams
                        stave_seam = (int((dy + 1.2) * 5.0) % 2 == 0) and abs( (dy * 5.0) - round(dy * 5.0) ) < 0.16
                        if stave_seam:
                            col = aka[2] if dy < 0 else dwd[2]
                        elif dy < -0.45:
                            col = aka[6] if ((x + y) % 4 != 0) else cha[6]
                        elif dy < -0.10:
                            col = aka[5]
                        elif dy < 0.28:
                            col = aka[4] if dx < 0.4 else aka[3]
                        elif dy < 0.62:
                            col = aka[2]
                        else:
                            col = aka[1]
                    c.px(x, y, col)

    # Heavy Forged Black-Iron Carrying Ring Plate (Kan) on right barrel flank (x=29..33, y=16..22)
    c.rect(29, 16, 33, 20, kur[0])
    c.rect(30, 17, 32, 19, kur[3])
    c.px(30, 17, stl[5])
    # Hanging heavy iron ring loop (y=19..23)
    c.frame(30, 19, 32, 22, kur[0])
    c.px(30, 20, stl[4])
    c.px(30, 21, stl[4])
    c.px(32, 21, kur[2])

    # --- Taut Stretched Rawhide Front Drumhead + Double Byo Tack Ring (cx=19.5, cy=21.5) ---
    fcx, fcy, frx, fry = 19.5, 21.5, 9.8, 11.0
    for y in range(int(fcy - fry - 2), int(fcy + fry + 2)):
        for x in range(int(fcx - frx - 2), int(fcx + frx + 2)):
            dx = (x - fcx) / frx
            dy = (y - fcy) / fry
            r = math.hypot(dx, dy)
            if r <= 1.04:
                if r > 0.94:
                    col = dwd[0]
                elif r > 0.80:
                    # Rawhide overlap collar wrapped over barrel lip
                    col = yel[4] if (dx + dy) < 0 else yel[2]
                else:
                    # Stretched warm cowhide striking head
                    if (dx + dy) < -0.35:
                        col = whi[6]
                    elif (dx + dy) < 0.15:
                        col = crm[6] if r > 0.35 else yel[5]
                    else:
                        col = yel[4] if r < 0.45 else crm[4]
                c.px(x, y, col)

    # Double ring of black-iron Byo dome tack studs around the rawhide collar
    for i in range(16):
        ang = (2.0 * math.pi * i) / 16.0
        tx = int(round(fcx + math.cos(ang) * (frx * 0.87)))
        ty = int(round(fcy + math.sin(ang) * (fry * 0.87)))
        c.px(tx, ty, kur[0])

    # Bold Traditional Black-Ink Mitsudomoe (삼파문) Crest painted in Drumhead Center
    for y in range(16, 28):
        for x in range(14, 26):
            dx = (x - fcx) / 4.3
            dy = (y - fcy) / 4.8
            rr = math.hypot(dx, dy)
            if 0.84 <= rr <= 1.02:
                c.px(x, y, kur[1])
    # Three swirling Tomoe comma heads around (19.5, 21.5)
    tomoe_pts = [
        (19, 19, kur[0]), (20, 19, kur[1]), (21, 20, kur[2]),
        (17, 22, kur[0]), (17, 23, kur[1]), (18, 21, kur[2]),
        (21, 23, kur[0]), (22, 22, kur[1]), (20, 24, kur[2]),
    ]
    for tx, ty, tcol in tomoe_pts:
        c.px(tx, ty, tcol)

    # --- Front Diagonal Timber Stand Legs, Cradle Arms & Hinoki Bachi Drumsticks ---
    # Front-left leg (x=9..12, y=29..45) & front-right leg (x=27..30, y=30..45)
    for lx0, ly0 in ((9, 29), (27, 30)):
        c.rect(lx0, ly0, lx0 + 3, 45, dwd[0])
        c.hline(lx0 + 1, lx0 + 2, ly0, flw[4])
        c.vline(lx0 + 1, ly0 + 1, 44, flw[3])
        c.vline(lx0 + 2, ly0 + 1, 44, dwd[3])
        c.px(lx0 + 1, ly0 + 2, org[4])  # brass tenon pin

    # Front & right-side mortised cross-rails supporting drum cradle
    c.rect(12, 38, 27, 41, dwd[0])
    c.hline(13, 26, 39, flw[3])
    c.hline(13, 26, 40, dwd[3])
    c.line(30, 39, 36, 35, dwd[0])
    c.line(30, 38, 36, 34, flw[3])

    # Pair of pale hinoki Bachi drumsticks resting on side bachi-rack pegs (x=31..42, y=31..37)
    c.line(31, 35, 41, 31, dwd[0])
    c.line(31, 34, 41, 30, yel[5])
    c.line(32, 37, 42, 33, dwd[0])
    c.line(32, 36, 42, 32, ced[6])

    return c


# ---------------------------------------------------------------------------
# 8. se-w01-doj-tame — 32x32px (2x2, Class A)
# 베기 수련용 젖은 다다미 말아 세운 받침 — Wooden tameshigiri test-cutting
# stand impaling a freshly rolled green tatami cylinder.
# ---------------------------------------------------------------------------
def make_doj_tame() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    mid = R["midori"]
    yel = R["yellow"]
    kur = R["kuro"]
    stl = R["steel"]

    # Ground contact shadow
    c.ellipse(15.5, 28.0, 11.2, 2.3, kur[0])
    c.hline(7, 24, 30, kur[1])

    # --- 3/4 Cross-Footed Square Timber Base (x=4..27, y=20..29) ---
    # Back-projecting cross foot (x=13..18, y=20..23)
    c.rect(13, 20, 18, 23, dwd[0])
    c.rect(14, 21, 17, 22, flw[3])

    # Horizontal main sleeper beam (x=4..27, y=23..28)
    c.rect(4, 23, 27, 28, dwd[0])
    c.px(4, 23, None)
    c.px(27, 23, None)
    c.hline(5, 26, 24, ced[5])     # 3/4 top deck of sleeper beam
    c.hline(5, 26, 25, flw[4])
    c.hline(5, 26, 26, flw[2])     # front vertical beam face
    c.hline(5, 26, 27, wod[1])

    # Front-projecting cross foot (x=12..19, y=24..29) overlapping forward in 3/4
    c.rect(12, 24, 19, 29, dwd[0])
    c.rect(13, 25, 18, 26, ced[5])  # 3/4 top face
    c.hline(13, 16, 25, ced[6])
    c.rect(13, 27, 18, 28, flw[2])  # front cut end

    # Central Mortise Collar Block + Vertical Hardwood Spike Post (x=12..19, y=17..24)
    c.rect(12, 20, 19, 24, dwd[0])
    c.hline(13, 18, 21, kur[3])     # forged iron reinforcing collar band
    c.px(14, 21, stl[5])
    c.rect(13, 22, 18, 23, wod[3])
    # Exposed wooden center post below tatami roll (x=14..17, y=18..21)
    c.rect(14, 18, 17, 21, dwd[0])
    c.vline(15, 18, 20, cha[6])
    c.vline(16, 18, 20, cha[4])

    # --- Freshly Soaked Rolled Green Tatami Cylinder (x=10..21, y=3..18) ---
    c.rect(10, 4, 21, 18, mid[0])
    for y in range(5, 18):
        c.px(10, y, mid[0])
        c.px(21, y, mid[0])
        for x in range(11, 21):
            rush_tex = ((x + y * 2) % 4) == 0
            if x <= 12:
                col = mid[5] if not rush_tex else mid[4]
            elif x <= 14:
                col = mid[6] if not rush_tex else mid[5]  # damp sunlit green igusa rush
            elif x <= 17:
                col = mid[4] if not rush_tex else mid[3]
            elif x <= 19:
                col = mid[3] if not rush_tex else mid[2]
            else:
                col = mid[1]
            c.px(x, y, col)
    # Rounded bottom rim of cylinder
    c.hline(11, 20, 18, mid[1])
    c.hline(12, 19, 19, mid[0])

    # Three tight golden-hemp binding cords around tatami roll (y=7, 12, 16)
    for ry in (7, 12, 16):
        c.hline(10, 21, ry, dwd[0])
        c.hline(11, 20, ry, yel[4])
        c.px(12, ry, yel[5])
        c.px(13, ry, yel[5])
        c.px(19, ry, cha[4])
        c.px(20, ry, cha[3])

    # Crisp 45-degree diagonal Kesa-giri test-cut slice notch on upper right (x=16..21, y=8..10)
    c.px(21, 8, None)
    c.px(20, 8, mid[0])
    c.px(19, 9, yel[4])  # exposed golden straw core inside fresh katana slice!
    c.px(20, 9, yel[3])
    c.px(21, 9, mid[0])
    c.px(17, 10, mid[0])
    c.px(18, 10, yel[4])
    c.px(19, 10, mid[1])

    # 3/4 Elliptical Top Spiral Face of Rolled Tatami + Protruding Hardwood Spike Tip (y=2..5)
    c.ellipse(15.5, 4.3, 5.6, 2.1, mid[0])
    c.ellipse(15.5, 4.3, 4.6, 1.5, mid[6])
    # Spiral rolled rush seam in top cross-section
    c.hline(13, 18, 4, yel[4])
    c.px(12, 4, mid[7])
    c.px(13, 3, mid[7])
    # Wooden center spike tip emerging 2px out the top center (x=15..16, y=2..4)
    c.rect(15, 2, 16, 4, cha[6])
    c.px(15, 2, yel[5])
    c.px(16, 3, cha[4])

    return c


# ---------------------------------------------------------------------------
# 9. se-w01-doj-gun — 48x32px (3x2, Class A)
# 전국시대 화승총(다네가시마)·화약통 랙 — Armory timber rack holding
# brass-banded matchlock arquebuses and leather powder flasks.
# ---------------------------------------------------------------------------
def make_doj_gun() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    org = R["orange"]
    red = R["red"]

    # Ground contact shadow
    c.rect(3, 28, 44, 29, kur[0])
    c.hline(5, 42, 30, kur[1])

    # --- Sengoku Armory Timber Teppo Stand & Lower Ammo Tray (x=3..44, y=4..29) ---
    # Left & right 3/4 timber trestle feet (x=3..9, x=38..44, y=23..29)
    for fx in (3, 38):
        c.rect(fx, 23, fx + 6, 29, dwd[0])
        c.px(fx, 23, None)
        c.px(fx + 6, 23, None)
        c.rect(fx + 1, 24, fx + 5, 25, ced[5])  # 3/4 top deck
        c.rect(fx + 1, 26, fx + 5, 28, wod[2])  # front cut end
        c.px(fx + 1, 26, kur[2])
        c.px(fx + 5, 26, kur[2])

    # Lower wooden ammunition tray shelf (x=8..39, y=20..27)
    c.rect(8, 20, 39, 27, dwd[0])
    c.hline(9, 38, 21, flw[4])                  # back 3/4 tray rim
    c.rect(9, 22, 38, 24, dwd[2])               # recessed dark tray interior
    c.hline(9, 38, 25, ced[5])                  # front tray 3/4 lip
    c.hline(9, 38, 26, wod[2])                  # front tray apron

    # Left & right upright notched rack stanchions (x=6..9, x=38..41, y=4..24)
    for ux, is_l in ((6, True), (38, False)):
        c.rect(ux, 4, ux + 3, 24, dwd[0])
        c.hline(ux + 1, ux + 2, 4, ced[6] if is_l else ced[5])  # 3/4 post cap
        c.vline(ux + 1, 5, 23, flw[4] if is_l else flw[3])
        c.vline(ux + 2, 5, 23, wod[2])

    # --- Lower Ammo Tray Gear: Hinawa Matchcord, 2 Kayaku-ire Powder Flasks & Lead Shot Box ---
    # 1) Coiled golden slow-burning hemp matchcord (hinawa, x=11..16, y=21..24)
    c.ellipse(13.5, 22.8, 2.6, 1.6, dwd[0])
    c.ellipse(13.5, 22.8, 1.9, 1.1, yel[4])
    c.px(12, 22, yel[5])
    c.px(13, 22, yel[5])
    c.px(15, 23, red[4])  # glowing/red tip cord tie

    # 2) Two curved lacquered leather Kayaku-ire gunpowder flasks (x=18..27, y=20..24)
    # Crimson leather flask
    c.rect(18, 21, 22, 24, dwd[0])
    c.rect(19, 21, 21, 23, aka[4])
    c.px(19, 21, red[4])
    c.px(18, 20, org[5])  # brass pouring spout
    # Dark brown leather flask
    c.rect(23, 21, 27, 24, dwd[0])
    c.rect(24, 21, 26, 23, cha[5])
    c.px(24, 21, cha[6])
    c.px(27, 20, org[5])  # brass pouring spout

    # 3) Open black-lacquered lead musket-ball box (tama-bako, x=29..36, y=20..24)
    c.rect(29, 20, 36, 24, kur[0])
    c.frame(30, 21, 35, 23, kur[3])
    for bx in (31, 33, 34):
        c.px(bx, 22, stl[5])  # gleaming round lead musket balls

    # --- Three Racked Sengoku Tanegashima Matchlock Arquebuses (y=6, 11, 16) ---
    for tier, gy in enumerate((6, 11, 16)):
        stock_hi = cha[6] if tier != 1 else aka[5]
        stock_lo = cha[4] if tier != 1 else aka[3]

        # 1) Long octagonal blued-steel barrel + full-length oak fore-stock (x=3..32, y=gy..gy+2)
        c.hline(3, 33, gy - 1, kur[0])
        c.hline(4, 32, gy + 2, dwd[0])
        # Flared octagonal muzzle at x=3..4
        c.vline(2, gy - 1, gy + 1, kur[0])
        c.px(3, gy, cwh[5])
        c.px(3, gy + 1, stl[3])
        # Barrel top gleam (y=gy) & wooden fore-stock below barrel (y=gy+1)
        for x in range(4, 32):
            c.px(x, gy, stl[5] if x < 22 else stl[4])
            c.px(x, gy + 1, stock_hi if x < 20 else stock_lo)
        # Three gleaming golden-brass barrel bands (dougane) clamping barrel to stock
        for bbx in (10, 18, 26):
            c.vline(bbx, gy, gy + 1, org[5])
            c.px(bbx + 1, gy + 1, org[3])

        # 2) Brass matchlock lockplate, flash pan & S-curved serpentine (x=31..34)
        c.rect(31, gy, 34, gy + 1, org[4])
        c.px(32, gy, yel[5])      # bright brass pan cover
        c.px(33, gy - 1, org[5])  # cocked S-serpentine jaw holding match

        # 3) Characteristic Japanese curved pistol-cheek Tanegashima buttstock (x=35..44)
        # Curves downward cleanly without a Western shoulder butt!
        c.rect(35, gy, 40, gy + 2, dwd[0])
        c.hline(35, 39, gy, stock_hi)
        c.hline(35, 40, gy + 1, stock_lo)
        c.rect(39, gy + 1, 44, gy + 3, dwd[0])
        c.hline(40, 43, gy + 1, stock_hi)
        c.hline(40, 43, gy + 2, stock_lo)
        c.px(43, gy + 2, org[4])  # brass butt-heel plate

    return c


# ---------------------------------------------------------------------------
# 10. se-w01-doj-flr — 64x32px (4x2, Class C, decal: true)
# 윤기 흐르는 도장 히노키 마룻바닥(바닥) — Walkable polished honey-toned
# hinoki wood dojo floorboards with crisp plank seams.
# Strict calm low-contrast walkable floor envelope: dL <= 20.0, adj <= 3.2!
# ---------------------------------------------------------------------------
def make_doj_flr() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    # Calm honey-toned hinoki subset (~18.2 OKLab dL total span, zero harsh scanline contrast):
    # earth[2]=#8d6b4f (seam/groove), earth[3]=#9c7a5a, earth[4]=#a98866,
    # earth[5]=#b89a78, cha[6]=#d0a068 (warm honey polish sheen)
    ear = R["earth"]
    cha = R["cha"]

    seam = ear[2]      # #8d6b4f crisp plank groove
    base_dk = ear[3]   # #9c7a5a shaded hinoki plank tone
    base_md = ear[4]   # #a98866 main warm hinoki plank tone
    base_lt = ear[5]   # #b89a78 polished sunlit hinoki tone
    sheen = cha[6]     # #d0a068 honey dojo window sheen

    # 4 horizontal hinoki floorboards across 32px height (8px per plank = Beodeul human scale)
    butt_joints: dict[int, tuple[int, ...]] = {
        0: (22, 50),
        1: (36,),
        2: (16, 44),
        3: (28, 56),
    }
    plank_bias = (0, 1, 0, -1)

    for y in range(32):
        plank = y // 8
        py = y % 8
        joints = butt_joints[plank]
        bias = plank_bias[plank]

        for x in range(64):
            # Horizontal plank seam at py == 7
            if py == 7:
                c.px(x, y, seam)
                continue

            # Staggered vertical plank butt-joint + tiny wooden dowel pins
            if x in joints:
                c.px(x, y, seam)
                continue
            if (x - 2 in joints or x + 2 in joints) and py in (2, 5):
                c.px(x, y, base_dk)
                continue

            # Determine individual board segment index for subtle board-to-board tone variation
            seg = sum(1 for jx in joints if x > jx)
            seg_tone = ((plank * 3 + seg * 2) % 3) - 1 + bias

            # Gentle diagonal dojo window polish sheen band sweeping top-left to center-right
            diag = (x * 0.55 + y * 1.1)
            in_sheen_core = (22.0 <= diag <= 34.0) or (48.0 <= diag <= 55.0)
            in_sheen_soft = (17.0 <= diag <= 39.0) or (45.0 <= diag <= 58.0)

            # Smooth 5-8px longitudinal hinoki wood-grain streaks (clustered, never 1px pepper noise)
            grain_wave = ((x // 5) + py * 2 + plank * 3) % 7

            if py == 0:
                # Subtle top-lit bevel along upper edge of each polished plank
                col = sheen if in_sheen_core else (base_lt if seg_tone >= 0 else base_md)
            elif py == 6:
                col = base_md if in_sheen_soft else base_dk
            else:
                if in_sheen_core and grain_wave in (1, 2, 3):
                    col = sheen
                elif in_sheen_soft or seg_tone > 0:
                    col = base_lt if grain_wave != 0 else base_md
                elif seg_tone < 0 and grain_wave in (0, 4):
                    col = base_dk
                else:
                    col = base_md if grain_wave != 5 else base_lt

            c.px(x, y, col)

    # Neat 1px perimeter kamachi bevel framing so the 4x2 dojo floor mat sits crisply as a decal
    c.hline(0, 63, 0, base_lt)
    c.vline(0, 0, 31, base_lt)
    c.hline(0, 63, 31, seam)
    c.vline(63, 0, 31, seam)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w01-doj-rack", 4, 3, "Class A", make_doj_rack),
    ("se-w01-doj-kendo", 3, 3, "Class A", make_doj_kendo),
    ("se-w01-doj-maki", 2, 3, "Class A", make_doj_maki),
    ("se-w01-doj-targ", 2, 3, "Class A", make_doj_targ),
    ("se-w01-doj-bow", 2, 3, "Class A", make_doj_bow),
    ("se-w01-doj-shrn", 3, 2, "Class A", make_doj_shrn),
    ("se-w01-doj-drum", 3, 3, "Class A", make_doj_drum),
    ("se-w01-doj-tame", 2, 2, "Class A", make_doj_tame),
    ("se-w01-doj-gun", 3, 2, "Class A", make_doj_gun),
    ("se-w01-doj-flr", 4, 2, "Class C (decal)", make_doj_flr),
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
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se01_castle_dojo_warfare - Batch se01_b02 Samurai Dojo, Kyudo & Armory (4x QA + 1x | sengoku-edo.json)",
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
        stage_y = y0 + 14 + (200 - sp4.height) // 2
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
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed objectgen_v2 verify: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
