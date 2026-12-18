#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for HG01 batch hg01_b05.

Slug: hg01_association_guild_hq / Batch: hg01_b05
Title: 길드 훈련장·전투력 측정실 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        cut: int,
        col: tuple[int, int, int, int],
    ) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
        steps: int = 96,
    ) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w01-trn-dmy (2x3 = 32x48, Class A)
# Armored combat training dummy mounted on a heavy shock-absorbing base.
# ---------------------------------------------------------------------------
def make_trn_dmy() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.5, 43.5, 12.0, 3.2, asp[0])

    # --- 1) Heavy Shock-Absorbing Octagonal Hydraulic Floor Base (x=4..27, y=36..45) ---
    c.chamfer_rect(4, 37, 27, 44, 3, kur[0])
    c.chamfer_rect(5, 38, 26, 42, 2, stl[3])      # 5px 3/4 heavy steel base deck
    c.ellipse_ring(15.5, 40.0, 8.5, 2.0, gls[5], steps=56)  # cyan impact-sensor ring
    c.hline(7, 24, 42, ibu[6])                    # crisp 1px front lip
    # Yellow/dark caution stripes around base skirt (y=43)
    for hx in range(7, 25):
        c.px(hx, 43, org[5] if hx % 2 == 0 else kur[1])

    # Heavy Recoil Coil-Spring Post Connecting Base to Torso (x=12..19, y=28..39)
    c.rect(12, 28, 19, 39, kur[0])
    for sy in range(29, 39, 2):
        c.hline(13, 18, sy, ibu[5])               # steel spring coil rib
        c.hline(13, 18, sy + 1, kur[2])
        c.px(13, sy, whi[6])

    # --- 2) Padded Sparring Arms Extending Left & Right (x=3..28, y=14..18) ---
    c.rect(3, 14, 28, 18, kur[0])
    c.rect(4, 15, 9, 17, cha[4])                  # left heavy leather sparring arm pad
    c.hline(4, 9, 15, cha[6])
    c.rect(22, 15, 27, 17, cha[3])                # right sparring arm pad
    c.hline(22, 27, 15, cha[5])

    # --- 3) Armored Mana-Impact Dummy Torso & Head (x=8..23, y=3..28) ---
    # Armored Head Unit with 4px 3/4 Top Crown & Target Sensor (x=11..20, y=3..11)
    c.chamfer_rect(11, 3, 20, 11, 2, kur[0])
    c.rect(12, 4, 19, 6, stl[4])                  # 3/4 head crown top
    c.hline(13, 18, 4, ibu[6])
    c.rect(12, 7, 19, 10, kur[2])
    c.hline(13, 18, 8, red[5])                    # glowing red critical head-strike sensor!
    c.px(15, 8, whi[6])

    # Heavy Composite Torso Armor & Leather Impact Pads (x=8..23, y=12..28)
    c.chamfer_rect(8, 12, 23, 28, 2, kur[0])
    c.rect(9, 12, 22, 14, ibu[5])                 # 3/4 shoulder armor top plane
    c.hline(9, 22, 14, whi[5])
    c.rect(9, 15, 22, 27, kur[3])                 # dark ballistic torso shell
    c.vline(9, 15, 26, stl[4])

    # Glowing Cyan Mana-Impact Bullseye Sensor on Chest + Strike Scuff Marks
    c.chamfer_rect(12, 16, 19, 23, 2, kur[1])
    c.frame(13, 17, 18, 22, gls[5])
    c.rect(15, 19, 16, 20, whi[6])                # center impact bullseye
    c.px(14, 19, tel[5])
    c.px(17, 20, tel[5])
    # Padded abdominal belt & impact meter bar at waist (y=25..26)
    c.hline(10, 21, 25, cha[4])
    c.hline(12, 19, 26, tel[5])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w01-trn-pch (2x3 = 32x48, Class A)
# Reinforced digital power-testing machine with glowing LED score readout.
# ---------------------------------------------------------------------------
def make_trn_pch() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(4, 43, 29, 45, asp[0])
    c.hline(6, 27, 46, asp[1])

    # --- 1) Diamond-Plate Steel Standing Platform Base (x=3..28, y=37..44) ---
    c.chamfer_rect(3, 37, 28, 44, 2, kur[0])
    c.rect(4, 38, 27, 41, stl[3])                 # 4px 3/4 tread-plate step top
    for tx in range(6, 26, 4):
        c.px(tx, 39, ibu[6])
        c.px(tx + 2, 40, ibu[5])
    c.hline(4, 27, 42, whi[5])                    # crisp 1px front step lip
    c.hline(4, 27, 43, kur[2])

    # Rear Upright Steel Spine Tower (x=7..24, y=18..38)
    c.rect(7, 18, 24, 38, kur[0])
    c.rect(8, 18, 23, 37, kur[2])
    c.rect(8, 18, 10, 37, stl[4])                 # left steel rib
    c.vline(8, 18, 37, ibu[6])
    c.rect(21, 18, 23, 37, stl[2])                # right steel rib

    # Ascending LED Mana-Power Bar Gauge on Spine Right Side (x=18..20, y=20..35)
    c.rect(18, 20, 20, 35, ink[0])
    c.hline(18, 20, 34, tel[4])
    c.hline(18, 20, 32, tel[5])
    c.hline(18, 20, 29, gls[6])
    c.hline(18, 20, 26, org[5])
    c.hline(18, 20, 23, red[5])
    c.hline(18, 20, 21, whi[6])

    # --- 2) Upper Overhanging Scoreboard Hood + LED Readout (x=4..27, y=2..19) ---
    c.chamfer_rect(4, 2, 27, 19, 2, kur[0])
    # 6px deep 3/4 Armored Top Hood Plane (y=3..8)
    c.rect(5, 3, 26, 7, ibu[5])
    c.hline(6, 25, 3, stl[3])
    c.rect(8, 4, 23, 6, red[3])                   # crimson hunter power-tester crown
    c.hline(5, 26, 8, whi[6])                     # crisp 1px front hood lip
    c.hline(5, 26, 9, kur[1])

    # Glowing Digital LED Score Display ("S: 999") (x=6..25, y=10..17)
    c.rect(5, 10, 26, 18, stl[3])
    c.rect(7, 11, 24, 16, ink[0])
    # Crisp glowing amber/red & cyan score digits
    c.rect(8, 12, 10, 15, gls[6])                 # S-rank indicator
    c.px(9, 13, whi[6])
    for dx in (13, 17, 21):
        c.rect(dx, 12, dx + 2, 15, org[5])
        c.px(dx + 1, 12, whi[6])
        c.px(dx + 1, 14, red[2])

    # --- 3) Heavy Crimson-Leather Hanging Punch Bag / Impact Sphere in Foreground (x=10..17, y=19..31) ---
    c.rect(13, 19, 15, 22, stl[5])                # hydraulic pivot arm dropping from hood
    c.ellipse(13.5, 26.5, 4.2, 5.0, red[0])
    c.ellipse(13.5, 26.5, 3.3, 4.1, red[3])
    c.ellipse(12.8, 25.5, 2.0, 2.5, red[4])
    c.rect(12, 24, 13, 25, whi[6])                # leather specular sheen + target cross
    c.hline(12, 15, 27, org[5])                   # target strike band

    return c


# ---------------------------------------------------------------------------
# 3. hg-w01-trn-wpn (3x3 = 48x48, Class A)
# Steel rack lined with training swords, staffs, and wooden daggers.
# ---------------------------------------------------------------------------
def make_trn_wpn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    wod = R["wood"]
    cha = R["cha"]
    gls = R["glass"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 43, 45, 45, asp[0])

    # --- 1) Heavy A-Frame Steel Gym Weapon Rack Structure (x=3..44, y=5..44) ---
    # 3/4 Floor Outrigger Runners on Left & Right (y=39..44)
    for lx0 in (3, 39):
        c.rect(lx0, 39, lx0 + 5, 44, kur[0])
        c.rect(lx0 + 1, 40, lx0 + 4, 42, ibu[5])
        c.hline(lx0 + 1, lx0 + 4, 42, whi[5])
        c.hline(lx0 + 1, lx0 + 4, 43, kur[2])

    # Lower Horizontal Base Tray with Rubber Mat (x=5..42, y=37..42)
    c.rect(5, 37, 42, 42, kur[0])
    c.rect(6, 38, 41, 40, kur[2])                 # 3/4 rubber butt-rest channel
    c.hline(6, 41, 41, stl[4])

    # Vertical Brushed-Steel Side Uprights (x=5..7 and x=40..42, y=6..40)
    c.rect(5, 6, 7, 40, kur[0])
    c.vline(6, 7, 39, cwh[5])
    c.rect(40, 6, 42, 40, kur[0])
    c.vline(41, 7, 39, stl[4])

    # 5px Deep 3/4 Top Notched Steel Crossbeam (x=4..43, y=5..10)
    c.rect(4, 5, 43, 10, kur[0])
    c.rect(5, 6, 42, 8, ibu[5])
    c.hline(5, 42, 9, whi[6])                     # crisp 1px front lip

    # Middle Retaining Bar (y=23..25)
    c.rect(6, 23, 41, 25, kur[0])
    c.hline(7, 40, 24, stl[4])

    # --- 2) Arrayed Training Weapons Standing in Rack ---
    # Left Group (x=10..20): 3 Blunted Steel & Hardwood Practice Broadswords
    for sx, is_wood in ((11, False), (15, True), (19, False)):
        c.vline(sx, 11, 15, kur[3])               # wrapped grip
        c.hline(sx - 1, sx + 1, 16, ibu[6] if not is_wood else cha[6])  # guard
        if is_wood:
            c.vline(sx, 17, 38, cha[5])           # oak bokken/wooden training sword
            c.vline(sx + 1, 17, 38, wod[3])
        else:
            c.vline(sx, 17, 38, cwh[5])           # blunted steel practice blade
            c.vline(sx + 1, 17, 38, stl[4])

    # Center Group (x=24..31): 2 Tall Blue-Padded Mana Sparring Staves (extending above top bar y=2..39)
    for tx in (25, 29):
        c.vline(tx, 3, 39, cha[5])                # ash staff core
        c.vline(tx + 1, 3, 39, wod[3])
        # Blue high-density foam strike sleeves at upper & lower ends
        c.rect(tx, 4, tx + 1, 11, blu[4])
        c.px(tx, 5, gls[6])
        c.rect(tx, 28, tx + 1, 35, blu[3])

    # Right Group (x=33..39): 3 Wooden Practice Daggers / Tanto racked on upper & mid hooks
    for dy in (14, 20, 30):
        c.px(34, dy, kur[3])
        c.vline(35, dy - 1, dy + 1, cha[6])
        c.hline(36, 39, dy, cha[6])
        c.hline(36, 38, dy + 1, wod[3])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w01-trn-rng (3x3 = 48x48, Class A)
# Padded steel sparring-ring corner post with tensioned training ropes.
# ---------------------------------------------------------------------------
def make_trn_rng() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow under raised sparring ring corner apron
    c.rect(4, 43, 46, 45, asp[0])

    # --- 1) Raised 3/4 Sparring Ring Corner Canvas Platform (x=3..46, y=24..44) ---
    c.rect(3, 24, 46, 44, kur[0])
    # Top 3/4 Padded Blue-Slate Canvas Mat Deck (x=4..45, y=25..37)
    c.rect(4, 25, 45, 37, nav[2])
    c.rect(14, 26, 45, 36, til_col := R["tile"][3])
    # Crisp white ring-boundary corner lines painted on canvas mat
    c.hline(17, 45, 29, cwh[5])
    c.vline(17, 29, 37, cwh[5])
    c.hline(4, 45, 38, whi[5])                    # crisp 1px front ring apron edge
    # Dark-navy ring skirt front elevation (y=39..43)
    c.rect(4, 39, 45, 43, nav[1])
    c.hline(6, 44, 41, gls[5])                    # cyan hunter gym trim stripe on skirt

    # --- 2) Heavy Steel Corner Post Anchor at Rear-Left Corner (x=7..14, y=4..36) ---
    c.rect(7, 4, 14, 36, kur[0])
    # 4px 3/4 Elliptical/Rounded Steel Post Cap (y=4..7)
    c.rect(8, 5, 13, 7, ibu[6])
    c.hline(9, 12, 5, whi[6])
    c.hline(8, 13, 7, whi[6])
    # Steel post shaft & bolted base flange on ring corner
    c.rect(8, 8, 13, 35, stl[4])
    c.vline(8, 8, 35, cwh[5])
    c.rect(6, 34, 15, 36, ibu[5])

    # --- 3) Three Tensioned Training Ropes Extending Right (East) & Forward (South)! ---
    # East Ropes (spanning horizontally from turnbuckles x=15..46 at y=10, 17, 24)
    for ry in (10, 17, 24):
        # Chrome turnbuckle tensioner hooks (x=14..18)
        c.rect(14, ry - 1, 18, ry + 1, kur[0])
        c.hline(15, 18, ry, ibu[6])
        # Taut white/cyan-braided hunter sparring rope extending right to tile edge
        c.hline(19, 47, ry - 1, kur[0])
        c.hline(19, 47, ry, whi[6])
        c.hline(19, 47, ry + 1, gls[5])

    # Diagonal Padded Crimson Corner Turnbuckle Cushion Facing Inside Ring (x=11..18, y=7..28)
    c.chamfer_rect(11, 7, 18, 28, 1, kur[0])
    c.rect(12, 8, 17, 10, red[4])                 # 3/4 top surface of corner pad
    c.hline(12, 17, 10, whi[6])
    c.rect(12, 11, 17, 27, red[3])                # vertical padded cushion face
    c.vline(12, 11, 27, red[4])
    # Crisp white vertical guild stripe on corner pad
    c.vline(14, 13, 24, whi[6])
    c.vline(15, 13, 24, gls[6])

    # South-going Front Ropes extending down-forward along left edge of ring (x=8..10, y=12..37)
    for rx, ry0, ry1 in ((9, 11, 35),):
        c.vline(rx - 1, ry0, ry1, kur[0])
        c.vline(rx, ry0, ry1, whi[6])
        c.vline(rx + 1, ry0, ry1, tel[5])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w01-trn-rfl (3x3 = 48x48, Class A)
# Wall-mounted reflex training grid lit with bright cyan target pads.
# ---------------------------------------------------------------------------
def make_trn_rfl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadows under bolted gym floor stanchions
    c.rect(5, 43, 13, 45, asp[0])
    c.rect(36, 43, 44, 45, asp[0])

    # Heavy Steel Floor Support Legs anchoring Reflex Board (x=6..11, x=36..41, y=36..44)
    for lx0 in (6, 36):
        c.rect(lx0, 36, lx0 + 5, 44, kur[0])
        c.rect(lx0 + 1, 37, lx0 + 4, 42, stl[4])
        c.vline(lx0 + 1, 37, 42, ibu[6])
        c.hline(lx0, lx0 + 5, 43, ibu[5])

    # --- 1) Armored Reflex Training Grid Chassis (x=4..43, y=3..38) ---
    c.chamfer_rect(4, 3, 43, 38, 2, kur[0])

    # 6px deep 3/4 Top Timing Console Hood (y=4..9)
    c.rect(5, 4, 42, 8, ibu[5])
    c.hline(6, 41, 4, stl[3])
    # Millisecond reaction timer display in center of top brow (x=17..30, y=5..7)
    c.rect(17, 5, 30, 7, ink[0])
    c.hline(19, 24, 6, org[5])                    # "0.12" ms LED digits
    c.hline(26, 28, 6, gls[6])
    c.hline(5, 42, 9, whi[6])                     # crisp 1px front hood lip
    c.hline(5, 42, 10, kur[1])

    # Dark Armored Sensor Matrix Backboard (x=6..41, y=11..36)
    c.rect(5, 11, 42, 37, stl[3])
    c.vline(5, 11, 37, cwh[5])
    c.rect(7, 11, 40, 35, ink[0])
    # Connecting optical sensor circuit traces linking the 3x3 target nodes
    for gx in (13, 23, 33):
        c.vline(gx, 13, 33, blu[1])
    for gy in (15, 23, 31):
        c.hline(11, 36, gy, blu[1])

    # --- 2) 3x3 Grid of Circular/Octagonal Reflex Strike Target Pads! ---
    # States: 2 = Blazing Active Cyan, 1 = Amber Bonus Target, 0 = Dark Standby Pad
    pad_states = [
        [2, 0, 0],
        [0, 2, 1],
        [0, 0, 2],
    ]
    xs = (13, 23, 33)
    ys = (15, 23, 31)
    for r_idx, cy in enumerate(ys):
        for c_idx, cx in enumerate(xs):
            st = pad_states[r_idx][c_idx]
            c.rect(cx - 3, cy - 3, cx + 3, cy + 3, kur[2])
            if st == 2:
                # Blazing active cyan target pad!
                c.rect(cx - 2, cy - 2, cx + 2, cy + 2, gls[5])
                c.rect(cx - 1, cy - 1, cx + 1, cy + 1, tel[5])
                c.px(cx, cy, whi[6])
                c.px(cx - 1, cy - 1, whi[6])
            elif st == 1:
                # High-speed amber/red reflex combo target!
                c.rect(cx - 2, cy - 2, cx + 2, cy + 2, org[4])
                c.rect(cx - 1, cy - 1, cx + 1, cy + 1, org[5])
                c.px(cx, cy, whi[6])
            else:
                # Standby dark rubberized sensor pad with dim blue ring
                c.rect(cx - 2, cy - 2, cx + 2, cy + 2, kur[1])
                c.px(cx, cy, blu[3])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w01-trn-hrd (3x2 = 48x32, Class B)
# Pair of lightweight metal agility hurdles with neon stripe bars.
# Staggered in 3/4 depth: rear hurdle higher, front hurdle lower & offset!
# ---------------------------------------------------------------------------
def make_trn_hrd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]

    def draw_hurdle(x0: int, x1: int, top_y: int, foot_y: int, is_front: bool) -> None:
        # Ground shadows under L-shaped floor stabilizer feet
        c.rect(x0, foot_y + 1, x0 + 4, foot_y + 2, asp[0])
        c.rect(x1 - 3, foot_y + 1, x1 + 1, foot_y + 2, asp[0])
        c.hline(x0 + 3, x1 - 2, foot_y + 1, asp[0])

        # 3/4 Horizontal Tubular L-Feet extending backward-to-forward (y=foot_y-3..foot_y)
        for fx in (x0, x1 - 2):
            c.rect(fx, foot_y - 3, fx + 2, foot_y, kur[0])
            c.vline(fx + 1, foot_y - 3, foot_y - 1, ibu[5] if is_front else stl[4])
            c.px(fx + 1, foot_y, org[5])          # rubber end-cap

        # Vertical Telescoping Metal Uprights (y=top_y+3..foot_y-2)
        for ux in (x0 + 1, x1 - 1):
            c.vline(ux - 1, top_y + 3, foot_y - 2, kur[0])
            c.vline(ux, top_y + 3, foot_y - 2, cwh[5] if is_front else stl[4])
            c.vline(ux + 1, top_y + 3, foot_y - 2, kur[1])
            c.px(ux, (top_y + foot_y) // 2, org[5])  # height-adjustment push pin

        # Top Neon-Striped Agility Crossbar (3px thick bar: 1px top plane + 2px front stripe face)
        c.rect(x0, top_y, x1, top_y + 4, kur[0])
        for x in range(x0 + 1, x1):
            stripe = ((x - x0) // 4) % 2
            if stripe == 0:
                top_c = whi[6] if is_front else cwh[5]
                frt_c = gls[6] if is_front else tel[4]  # neon cyan agility stripe!
            else:
                top_c = kur[3]
                frt_c = kur[1]
            c.px(x, top_y + 1, top_c)
            c.px(x, top_y + 2, frt_c)
            c.px(x, top_y + 3, frt_c)

    # Rear Agility Hurdle (x=4..35, top_y=3, foot_y=18)
    draw_hurdle(4, 35, 3, 18, False)
    # Front Agility Hurdle staggered right & forward (x=12..43, top_y=13, foot_y=28)
    draw_hurdle(12, 43, 13, 28, True)

    return c


# ---------------------------------------------------------------------------
# 7. hg-w01-trn-wgt (4x2 = 64x32, Class B)
# Heavy steel gym rack holding oversized hunter-grade barbells and plates.
# ---------------------------------------------------------------------------
def make_trn_wgt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 61, 30, asp[0])

    # --- 1) Heavy Steel Gym Rack Frame & Feet (x=10..53, y=9..29) ---
    # Heavy A-frame steel legs on left & right (x=11..15, x=48..52)
    for lx0 in (11, 48):
        c.rect(lx0, 9, lx0 + 4, 29, kur[0])
        c.rect(lx0 + 1, 10, lx0 + 3, 27, stl[3])
        c.vline(lx0 + 1, 10, 27, ibu[5])
        c.rect(lx0 - 1, 27, lx0 + 5, 29, kur[1])  # rubberized floor foot
        c.hline(lx0, lx0 + 4, 27, ibu[5])

    # --- 2) Lower & Mid 3/4 Shelves Loaded with Heavy Hexagonal Hunter Dumbbells ---
    # Lower Shelf (y=21..26): 3 pairs of massive plates / kettlebells
    c.rect(14, 22, 49, 26, kur[0])
    c.hline(15, 48, 23, stl[4])                   # shelf rail
    for px0, ring_c in ((18, gls[5]), (29, org[5]), (40, red[4])):
        c.rect(px0, 20, px0 + 5, 25, kur[0])
        c.rect(px0 + 1, 21, px0 + 4, 24, kur[2])
        c.hline(px0 + 1, px0 + 4, 21, ring_c)     # color-coded weight grade band

    # Mid Dumbbell Rack Tier (y=13..19): 5 oversized hexagonal hunter dumbbells!
    c.rect(14, 15, 49, 19, kur[0])
    c.hline(15, 48, 16, ibu[5])
    c.hline(15, 48, 18, kur[2])
    for dx in range(17, 46, 6):
        # Hexagonal left/right iron heads + knurled chrome grip in middle
        c.rect(dx, 13, dx + 4, 17, kur[1])
        c.vline(dx, 13, 17, kur[3])
        c.vline(dx + 4, 13, 17, kur[3])
        c.vline(dx + 2, 14, 16, whi[6])           # chrome handle center
        c.px(dx + 1, 14, gls[6])

    # --- 3) Oversized S-Rank Hunter Barbell Mounted Across Top J-Hooks (x=2..61, y=2..13) ---
    # Thick Knurled Chrome Olympic Bar (x=2..61, y=6..8)
    c.hline(2, 61, 6, kur[0])
    c.hline(2, 61, 7, whi[6])
    c.hline(2, 61, 8, stl[4])
    # Center knurl mark
    c.rect(30, 6, 33, 8, ibu[5])

    # Massive Triple-Stacked Mana-Iron Bumper Plates on Left (x=4..12) & Right (x=51..59)!
    # Left 3 stacked plates (inner largest -> outer collar)
    for px0, hy, ring_col in ((10, 5, gls[6]), (7, 5, tel[5]), (5, 4, org[5])):
        c.rect(px0 - 1, 7 - hy, px0 + 1, 7 + hy, kur[0])
        c.vline(px0, 8 - hy, 6 + hy, kur[3])
        c.px(px0, 8 - hy, ibu[6])                 # 3/4 top edge of round plate
        c.px(px0, 6, ring_col)                    # glowing mana-weight calibration ring
        c.px(px0, 8, ring_col)
    # Right 3 stacked plates
    for px0, hy, ring_col in ((53, 5, gls[6]), (56, 5, tel[5]), (58, 4, org[5])):
        c.rect(px0 - 1, 7 - hy, px0 + 1, 7 + hy, kur[0])
        c.vline(px0, 8 - hy, 6 + hy, kur[2])
        c.px(px0, 8 - hy, ibu[5])
        c.px(px0, 6, ring_col)
        c.px(px0, 8, ring_col)

    return c


# ---------------------------------------------------------------------------
# 8. hg-w01-trn-hyd (2x3 = 32x48, Class A)
# Sleek sports hydration dispenser stocked with blue recovery flasks.
# ---------------------------------------------------------------------------
def make_trn_hyd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(6, 43, 27, 45, asp[0])

    # --- 1) Upper Chilled Mana-Electrolyte Cylinder Reservoir + 4px 3/4 Lid (x=9..22, y=2..16) ---
    c.chamfer_rect(9, 2, 22, 16, 2, kur[0])
    # 4px deep 3/4 Elliptical White/Chrome Cap (y=3..6)
    c.rect(10, 3, 21, 5, cwh[5])
    c.hline(11, 20, 3, cwh[3])
    c.hline(10, 21, 6, whi[6])                    # crisp 1px front lid lip
    # Clear Glass Tank Filled with Glowing Blue-Cyan Recovery Electrolyte (y=7..15)
    c.rect(10, 7, 21, 9, gls[3])                  # air headspace at top of tank
    c.rect(10, 10, 21, 15, blu[4])                # chilled sapphire electrolyte liquid
    c.hline(10, 21, 10, gls[6])                   # liquid meniscus ring!
    c.vline(11, 7, 15, whi[6])                    # crisp vertical cylinder reflection
    c.vline(12, 10, 15, tel[5])

    # --- 2) Main Sleek Stainless & White Hydration Dispenser Body (x=6..25, y=16..44) ---
    c.rect(6, 16, 25, 44, kur[0])
    # 4px 3/4 Shoulder Deck around Reservoir Neck (y=16..19)
    c.rect(7, 16, 24, 18, cwh[4])
    c.hline(7, 24, 19, whi[6])                    # crisp front shoulder edge

    # Recessed Dispensing Alcove with Dual Taps & Drip Grate (x=8..23, y=20..28)
    c.rect(7, 20, 24, 42, cwh[3])
    c.vline(7, 20, 42, whi[5])
    c.rect(9, 20, 22, 28, ink[0])
    # Cold Cyan Mana Tap (left) & Teal Stamina Tap (right)
    c.rect(12, 21, 13, 23, gls[6])
    c.rect(18, 21, 19, 23, tel[5])
    # Filled sport flask sitting on stainless drip grate!
    c.rect(12, 24, 14, 27, gls[5])
    c.px(12, 24, whi[6])
    c.hline(9, 22, 28, ibu[6])                    # stainless drip-tray grate

    # Lower Refrigerated Display Cabinet Stocked with Rows of Blue Recovery Flasks (x=9..22, y=30..41)
    c.rect(9, 30, 22, 41, gls[1])
    c.frame(9, 30, 22, 41, stl[4])
    # 2 Shelves of Glowing Blue Recovery Flasks Inside!
    for sy in (31, 36):
        for fx in (11, 15, 19):
            c.rect(fx, sy + 1, fx + 1, sy + 3, gls[6] if fx != 15 else tel[5])
            c.px(fx, sy, whi[6])                  # white sport bottle cap
        c.hline(10, 21, sy + 4, ibu[5])

    # Stainless Base Kickplate (y=43)
    c.hline(7, 24, 43, ibu[5])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w01-trn-lck (3x3 = 48x48, Class A)
# Clean dark-gray steel gym lockers with numbered ventilation slots.
# ---------------------------------------------------------------------------
def make_trn_lck() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    nav = R["navy"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 44, 45, 45, asp[0])
    c.hline(6, 43, 46, asp[1])

    # --- 1) 3-Bay Steel Gym Locker Bank Body (x=3..44, y=2..44) ---
    c.rect(3, 2, 44, 44, kur[0])

    # 6px deep 3/4 Flat Steel Locker Roof Plane (y=3..8)
    c.rect(4, 3, 43, 8, stl[3])
    c.hline(4, 43, 3, stl[2])
    c.vline(4, 3, 8, ibu[5])
    # Roof bay seam lines carrying front-to-back across top plane!
    c.vline(17, 3, 8, kur[2])
    c.vline(30, 3, 8, kur[2])
    # Gym gear bag / folded towel resting on top of left locker roof for rich 3/4 cues (x=6..14, y=3..6)
    c.rect(6, 4, 14, 7, nav[3])
    c.hline(7, 13, 4, gls[5])

    # Crisp 1px Front Locker Roof Lip (y=9) & 1px Overhang Shadow (y=10)
    c.hline(4, 43, 9, ibu[6])
    c.hline(4, 43, 10, kur[0])

    # --- 2) Three Tall Vertical Dark-Gray Steel Locker Doors (y=11..41) ---
    bays = [(4, 16), (18, 29), (31, 43)]
    for idx, (bx0, bx1) in enumerate(bays):
        c.rect(bx0, 11, bx1, 41, kur[3] if idx == 0 else stl[2])
        c.vline(bx0, 11, 41, stl[4])              # sunlit left door edge
        if idx < 2:
            c.vline(bx1 + 1, 11, 41, kur[0])      # vertical door gap

        # Numbered Metallic Nameplate Badge near Top (y=12..14)
        mx = (bx0 + bx1) // 2
        c.rect(mx - 2, 12, mx + 2, 14, ibu[6])
        c.px(mx, 13, nav[1])

        # Upper Stamped Louver Ventilation Slots (y=16..20)
        for vy in (16, 18, 20):
            c.hline(bx0 + 2, bx1 - 2, vy, kur[1])
            c.hline(bx0 + 2, bx1 - 2, vy + 1, stl[4])

        # Electronic Wristband Smart-Lock Handle + Glowing Cyan/Green Status LED (y=25..28)
        hx = bx1 - 3
        c.rect(hx, 25, hx + 1, 28, kur[1])
        c.px(hx, 25, tel[5] if idx != 1 else gls[6])
        c.px(hx, 27, whi[6])

        # Lower Stamped Louver Ventilation Slots (y=34..38)
        for vy in (34, 36, 38):
            c.hline(bx0 + 2, bx1 - 2, vy, kur[1])
            c.hline(bx0 + 2, bx1 - 2, vy + 1, stl[3])

    # Recessed Dark-Steel Plinth Kickplate (y=42..43)
    c.hline(4, 43, 42, kur[1])
    c.hline(4, 43, 43, stl[3])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w01-trn-mat (4x2 = 64x32, Class D, decal=true)
# Flat interlocking blue-gray padded gym floor mat decal.
# Calm low-contrast walkable floor palette (dL <= 17.0, adj <= 2.7), zero shadow!
# ---------------------------------------------------------------------------
def make_trn_mat() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    til = R["tile"]
    pav = R["pavement"]
    tar = R["tarmac"]
    gls = R["glass"]

    # Interlocking EVA padded blue-gray sparring mat (x=1..62, y=1..30)
    # Restricted to til[1..3] + pav[2..3] + tar[2..3] + gls[3] (L=34..50, span ~16 dL!)
    c.rect(1, 1, 62, 30, tar[2])
    c.rect(2, 2, 61, 29, til[2])

    # Checkerboard of 16x14 EVA foam puzzle-mats (4 cols x 2 rows)
    for r in range(2):
        for col_i in range(4):
            x0 = 2 + col_i * 15
            x1 = min(61, x0 + 14)
            y0 = 2 + r * 14
            y1 = min(29, y0 + 13)
            mat_col = til[2] if (r + col_i) % 2 == 0 else pav[2]
            c.rect(x0, y0, x1, y1, mat_col)

    # Interlocking puzzle-tooth seams along vertical & horizontal mat joints
    for jx in (16, 31, 46):
        c.vline(jx, 2, 29, tar[2])
        for ty in range(4, 28, 4):
            c.px(jx - 1, ty, pav[2])
            c.px(jx + 1, ty + 2, til[2])
    c.hline(2, 61, 15, tar[2])
    for tx in range(5, 59, 4):
        c.px(tx, 14, pav[2])
        c.px(tx + 2, 16, til[2])

    # Calm blue-slate sparring ring boundary box & center stance markers
    c.frame(5, 4, 58, 27, til[3])
    c.vline(24, 12, 19, gls[3])                   # left fighter start line
    c.vline(39, 12, 19, gls[3])                   # right fighter start line

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w01-trn-dmy", 2, 3, "Class A", make_trn_dmy),
    ("hg-w01-trn-pch", 2, 3, "Class A", make_trn_pch),
    ("hg-w01-trn-wpn", 3, 3, "Class A", make_trn_wpn),
    ("hg-w01-trn-rng", 3, 3, "Class A", make_trn_rng),
    ("hg-w01-trn-rfl", 3, 3, "Class A", make_trn_rfl),
    ("hg-w01-trn-hrd", 3, 2, "Class B", make_trn_hrd),
    ("hg-w01-trn-wgt", 4, 2, "Class B", make_trn_wgt),
    ("hg-w01-trn-hyd", 2, 3, "Class A", make_trn_hyd),
    ("hg-w01-trn-lck", 3, 3, "Class A", make_trn_lck),
    ("hg-w01-trn-mat", 4, 2, "Class D (decal)", make_trn_mat),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG01 Hunter Association & S-Rank Guild HQ - Batch hg01_b05 Guild Gym & Power Testing (4x QA | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 34, 46, 255), outline=(56, 68, 88, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(50, 58, 75, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(82, 96, 120, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 47, 62, 255), outline=(86, 100, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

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
