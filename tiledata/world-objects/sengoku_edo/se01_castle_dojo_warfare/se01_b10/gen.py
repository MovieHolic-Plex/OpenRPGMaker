#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se01_b10.

World: sengoku_edo / Category: se01_castle_dojo_warfare / Batch: se01_b10
Title: 관청(부교쇼)·감옥 창살·형벌 기구 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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
# 1. se-w01-gov-desk (4x2 = 64x32, Class A)
# 에도 마치부교 재판상·문서·붓통
# Elevated dark timber magistrate platform with scroll ledger, ink box, and lacquered fan.
# ---------------------------------------------------------------------------
def make_gov_desk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    ink = R["ink"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    nav = R["navy"]
    blu = R["blue"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow under magistrate desk dais
    c.rect(2, 28, 61, 29, asp[0])
    c.hline(5, 58, 30, asp[1])

    # --- 1) Elevated Dark-Zelkova Magistrate Bench Platform (x=2..61, y=6..28) ---
    c.rect(2, 6, 61, 28, dwd[0])
    c.px(2, 6, None)
    c.px(61, 6, None)
    c.px(2, 28, None)
    c.px(61, 28, None)

    # 3/4 Top-left lit darkwood perimeter rail & polished keyaki tabletop (y=7..20)
    c.hline(3, 60, 6, dwd[2])
    c.hline(3, 58, 7, wod[4])
    c.vline(3, 7, 20, wod[4])
    c.vline(60, 7, 20, dwd[2])

    # Polished zelkova plank grain across top plane (x=4..59, y=8..19)
    c.rect(4, 8, 59, 19, dwd[3])
    for py in range(8, 20):
        for px in range(4, 60):
            if py in (11, 15):
                c.px(px, py, dwd[2])  # horizontal plank seam
            elif py in (8, 12, 16) and px < 50:
                c.px(px, py, wod[3] if (px + py * 3) % 7 != 0 else wod[4])
            elif (px * 3 + py * 5) % 11 == 0:
                c.px(px, py, wod[2])

    # Brass corner kanagu fittings on 3/4 tabletop corners
    for gx, gy in ((3, 7), (58, 7), (3, 19), (58, 19)):
        c.rect(gx, gy, gx + 2, gy + 1, cha[6])
        c.px(gx, gy, org[5])
        c.px(gx + 1, gy + 1, cha[7])

    # --- 2) Front Vertical Magistrate Riser Apron & Bracket Feet (y=20..28) ---
    c.hline(3, 60, 20, wod[5])       # crisp sunlit front tabletop arris
    c.hline(3, 60, 21, dwd[2])
    c.rect(3, 22, 60, 27, dwd[1])

    # Four recessed official Bugyosho panels with gilded brass studs
    for bx0, bx1 in ((5, 17), (19, 31), (32, 44), (46, 58)):
        c.rect(bx0, 23, bx1, 26, kur[1])
        c.frame(bx0, 23, bx1, 26, dwd[3])
        c.hline(bx0 + 1, bx1 - 1, 24, dwd[2])
        mcx = (bx0 + bx1) // 2
        c.px(mcx, 24, cha[7])
        c.px(mcx - 1, 25, org[4])
        c.px(mcx + 1, 25, cha[5])

    # Carved bracket feet cutouts along bottom sill (y=27..28)
    for fx0, fx1 in ((9, 18), (24, 39), (45, 54)):
        c.rect(fx0, 27, fx1, 28, asp[0])
    for foot_x in (4, 20, 41, 57):
        c.hline(foot_x, foot_x + 2, 28, cha[5])  # brass foot shoes

    # --- 3) Left Prop: Bound Indigo Criminal Casebooks (Oshioki-cho, x=6..15, y=9..17) ---
    c.hline(7, 16, 18, dwd[1])       # cast shadow on tabletop
    # Lower stacked ledger edge
    c.rect(6, 15, 15, 17, kin[4])
    c.hline(6, 15, 17, kin[2])
    # Top indigo-cover ledger book
    c.rect(6, 9, 15, 15, nav[1])
    c.rect(7, 10, 14, 14, nav[2])
    c.hline(6, 14, 9, blu[2])        # top-left lit cover highlight
    c.vline(6, 9, 15, nav[3])
    # White thread stab-binding (fukurotoji) along left spine (x=7)
    for sy in (10, 12, 14):
        c.px(7, sy, whi[5])
    # Vertical white paper title slip (daisen) with ink strokes
    c.rect(11, 10, 12, 14, whi[6])
    c.px(11, 11, ink[1])
    c.px(12, 13, ink[1])

    # --- 4) Center Prop: Unrolled Trial Verdict Scroll Ledger & Red Seals (x=18..38, y=8..18) ---
    c.hline(19, 39, 19, dwd[1])      # scroll shadow
    # Left rolled wooden spindle & paper roll (x=18..20, y=8..18)
    c.px(19, 7, red[3])              # red wooden roller tip top
    c.px(19, 18, red[2])             # red wooden roller tip bottom
    c.rect(18, 8, 20, 17, kin[3])
    c.vline(18, 8, 17, whi[6])       # sunlit roll cylinder
    c.vline(20, 8, 17, kin[1])
    # Unrolled crisp washi sheet (x=21..36, y=9..17)
    c.rect(21, 9, 36, 17, crm[6])
    c.hline(21, 36, 9, whi[6])
    c.hline(21, 36, 17, kin[3])
    # Right rolled edge & brass paperweight bar (bunchin)
    c.vline(37, 9, 17, whi[5])
    c.vline(38, 9, 17, kin[2])
    c.vline(35, 10, 16, cha[7])      # gleaming brass paperweight bar
    c.px(35, 10, yel[5])
    # Vertical sumi-ink trial calligraphy columns & bright red Bugyosho Hanko seals
    for col_x in (23, 26, 29, 32):
        for ty in range(10, 16):
            if (col_x + ty) % 2 == 0:
                c.px(col_x, ty, ink[1])
    # Official vermilion magistrate seal stamps
    c.rect(23, 14, 24, 15, red[3])
    c.px(23, 14, red[4])
    c.rect(31, 14, 32, 15, red[2])

    # --- 5) Center-Right Prop: Black-Lacquer Suzuribako Inkstone Box (x=41..48, y=9..16) ---
    c.hline(42, 49, 17, dwd[1])
    c.rect(41, 9, 48, 16, kur[0])
    c.frame(41, 9, 48, 16, kur[3])
    c.hline(41, 47, 9, kur[5])       # glossy urushi rim
    # Wet sumi inkwell & grinding slant inside inkstone
    c.rect(42, 10, 45, 14, kur[1])
    c.rect(43, 10, 44, 11, ink[0])   # glossy wet sumi pool
    c.px(43, 10, stl[4])             # wet specular glint
    # Tiny golden brass water dropper (suiteki) on right compartment
    c.rect(46, 11, 47, 12, cha[7])
    c.px(46, 11, yel[5])
    # Resting sumi inkstick
    c.vline(46, 13, 15, kur[2])
    c.px(46, 14, cha[6])

    # --- 6) Foreground Folding Court Fan (Magistrate Tessen, x=35..45, y=16..19) ---
    fan_pts = [
        (35, 18, stl[4]), (36, 18, kur[2]), (37, 17, kur[3]), (38, 17, cha[7]),
        (39, 17, kur[2]), (40, 16, kur[4]), (41, 16, cha[6]), (42, 16, kur[2]),
        (43, 15, whi[6]), (44, 15, cha[7]), (45, 15, kur[1]),
        (37, 18, kur[0]), (39, 18, kur[0]), (41, 17, kur[0]), (43, 16, kur[1]),
    ]
    for fx, fy, fc in fan_pts:
        c.px(fx, fy, fc)

    # --- 7) Far-Right Prop: Tall Upright Brush Cylinder (Fudetate) & Two Brushes (x=51..56, y=3..17) ---
    c.hline(52, 57, 17, dwd[1])
    # Two bamboo-handled calligraphy brushes protruding above rim (y=3..9)
    # Brush 1 (left, white goat-hair tip dipped in sumi)
    c.px(52, 3, ink[0])
    c.px(52, 4, whi[6])
    c.vline(52, 5, 8, cha[6])
    # Brush 2 (right, taller upright bamboo shaft)
    c.px(55, 2, ink[1])
    c.px(55, 3, whi[5])
    c.vline(55, 4, 8, ced[5])
    # Carved darkwood cylindrical brush pot (x=51..56, y=8..16)
    c.rect(51, 9, 56, 16, dwd[1])
    c.hline(52, 55, 8, kur[0])       # hollow pot opening
    c.hline(51, 55, 9, wod[5])       # lit front cylinder rim
    c.vline(51, 9, 16, wod[4])       # left cylinder highlight
    c.vline(52, 10, 16, dwd[3])
    c.vline(56, 9, 16, dwd[0])       # right cylinder shade
    c.hline(52, 55, 13, cha[6])      # decorative brass band around pot
    c.hline(51, 56, 16, kur[0])

    return c


# ---------------------------------------------------------------------------
# 2. se-w01-gov-cell (4x3 = 64x48, Class A)
# 두꺼운 각목 짠 에도 감옥(로야) 창살 벽
# Heavy vertical square-timber Edo jailhouse barred wall fitted with iron slide bolt.
# ---------------------------------------------------------------------------
def make_gov_cell() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    flg = R["flagstone"]
    stl = R["steel"]
    kur = R["kuro"]
    ink = R["ink"]
    cha = R["cha"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow along base of prison cage wall
    c.rect(1, 44, 62, 46, asp[0])
    c.hline(3, 60, 47, asp[1])

    # --- 1) Carved Granite Roya Foundation Sill Curb (x=1..62, y=39..44) ---
    c.rect(1, 39, 62, 44, stn[0])
    # 3/4 top stone ledge (y=39..40)
    c.hline(2, 61, 39, stn[4])
    c.hline(2, 56, 39, stn[5])
    c.hline(2, 61, 40, stn[3])
    # Front stone block face (y=41..43) with mortar joints
    c.rect(2, 41, 61, 43, flg[2])
    c.hline(2, 61, 41, stn[3])
    for jx in (14, 26, 38, 50):
        c.vline(jx, 39, 43, stn[1])
        c.vline(jx + 1, 40, 43, stn[4])

    # --- 2) Deep Dark Roya Cell Interior Backdrop Behind Bars (x=3..60, y=10..39) ---
    c.rect(3, 10, 60, 39, kur[0])
    # Faint interior wooden tatami/plank floor line visible through lower bar gaps
    c.hline(5, 58, 35, dwd[1])
    c.hline(5, 58, 36, dwd[0])

    # --- 3) Heavy Top Lintel Beam (Kabuki) in Crisp 3/4 Top+Front View (x=1..62, y=3..11) ---
    c.rect(1, 3, 62, 11, dwd[0])
    # 3/4 Top plane of massive timber head-beam (y=4..7)
    c.rect(2, 4, 61, 7, wod[4])
    c.hline(2, 58, 4, ced[5])        # top-left sunlit beam arris
    c.hline(2, 61, 5, ced[4])
    for gx in range(4, 60, 5):
        c.hline(gx, min(60, gx + 2), 6, wod[3])
    c.hline(2, 61, 7, ced[5])        # sharp front top arris
    # Front vertical face of top lintel beam (y=8..10)
    c.rect(2, 8, 61, 10, dwd[3])
    c.hline(2, 61, 10, dwd[1])
    # Heavy wrought-iron bolt studs along top beam
    for bx in (5, 13, 24, 39, 50, 58):
        c.rect(bx, 8, bx + 1, 9, stl[2])
        c.px(bx, 8, stl[5])

    # Helper to paint a heavy 3/4 square vertical timber post or bar
    def draw_timber_post(x0: int, x1: int, y0: int, y1: int, heavy: bool = False) -> None:
        c.rect(x0, y0, x1, y1, dwd[1] if heavy else wod[2])
        c.vline(x0, y0, y1, dwd[0])
        c.vline(x1, y0, y1, dwd[0])
        if x1 - x0 >= 3:
            c.vline(x0 + 1, y0, y1, ced[4] if not heavy else wod[4])
            for xx in range(x0 + 2, x1 - 1):
                c.vline(xx, y0, y1, wod[3] if not heavy else dwd[4])
            c.vline(x1 - 1, y0, y1, dwd[2])
            # Subtle woodgrain knots
            for yy in range(y0 + 3, y1 - 2, 6):
                c.px(x0 + 2, yy, dwd[2])
        else:
            # 3px crisp square prison bar (left outline/bevel, bright face, dark right edge)
            c.vline(x0, y0, y1, ced[4])
            c.vline(x0 + 1, y0, y1, wod[3])
            c.vline(x1, y0, y1, dwd[1])

    # --- 4) Outer Corner Pillars & Central Kuguri-do Wicket Door Jamb Pillars ---
    draw_timber_post(2, 6, 8, 39, heavy=True)
    draw_timber_post(57, 61, 8, 39, heavy=True)
    draw_timber_post(23, 26, 10, 39, heavy=True)
    draw_timber_post(37, 40, 10, 39, heavy=True)

    # Bottom wooden sill beam (Shikii) resting on granite curb (y=37..39)
    c.rect(6, 37, 57, 39, dwd[3])
    c.hline(6, 57, 37, wod[4])
    c.hline(6, 57, 39, dwd[0])

    # --- 5) Thick Square Vertical Prison Bars (Ro-goushi) ---
    # Left cell bay bars (x=9..11, 14..16, 19..21)
    for bx in (9, 14, 19):
        y_end = 33 if bx == 14 else 36  # middle bar stops above low meal-tray pass slot!
        draw_timber_post(bx, bx + 2, 11, y_end, heavy=False)

    # Low wooden meal-tray pass box frame in left bay (x=12..18, y=33..37)
    c.frame(12, 33, 18, 37, wod[4])
    c.rect(13, 34, 17, 36, ink[0])
    c.hline(12, 18, 33, ced[5])

    # Right cell bay bars (x=42..44, 47..49, 52..54)
    for bx in (42, 47, 52):
        draw_timber_post(bx, bx + 2, 11, 36, heavy=False)

    # Central Bay Upper Transom Bars (y=11..20) above low crawl-in Kuguri-do wicket gate
    for bx in (28, 31, 34):
        c.vline(bx, 11, 20, ced[4])
        c.vline(bx + 1, 11, 20, dwd[2])

    # --- 6) Heavy Mid Cross-Beam & Low Crawl-in Kuguri-do Wicket Door (x=26..37, y=20..39) ---
    # Mid horizontal timber transom rail over wicket door (x=23..40, y=20..23)
    c.rect(23, 20, 40, 23, dwd[2])
    c.hline(23, 40, 20, ced[4])
    c.hline(23, 40, 23, dwd[0])

    # Wicket door recessed timber frame & thick vertical door bars (x=26..37, y=24..38)
    c.frame(26, 24, 37, 38, wod[4])
    c.vline(27, 25, 37, dwd[3])
    c.vline(36, 25, 37, dwd[2])
    for dbx in (29, 32, 34):
        c.vline(dbx, 25, 37, ced[3])
        c.vline(dbx + 1, 25, 37, dwd[1])

    # --- 7) Wrought-Iron Horizontal Reinforcing Straps, Heavy Slide Bolt & Padlock ---
    # Iron tie-straps across left & right bays at y=16..17 and y=29..30
    for iy in (16, 29):
        c.hline(3, 25, iy, stl[3])
        c.hline(3, 25, iy + 1, stl[1])
        c.hline(38, 60, iy, stl[3])
        c.hline(38, 60, iy + 1, stl[1])
        for rx in (4, 10, 15, 20, 24, 39, 43, 48, 53, 59):
            c.px(rx, iy, stl[5])     # gleaming iron rivet heads

    # Heavy wrought-iron hinges on left jamb of wicket door (x=25..28, y=26 and y=35)
    for hy in (26, 35):
        c.rect(25, hy, 28, hy + 1, stl[2])
        c.px(26, hy, stl[5])

    # Massive sliding iron bar bolt (Kannuki) locking wicket door across right jamb (x=31..41, y=29..32)
    c.rect(31, 30, 41, 31, stl[2])
    c.hline(31, 40, 29, stl[5])      # top-left lit forged steel edge
    c.hline(31, 41, 32, kur[0])
    # Iron keeper staples holding the slide bolt
    for kx in (33, 39):
        c.rect(kx, 29, kx + 1, 32, stl[1])
        c.px(kx, 29, stl[6])

    # Heavy Edo iron padlock with brass keyhole hanging at (x=36..39, y=32..36)
    c.vline(37, 31, 33, stl[4])      # shackle loop
    c.vline(38, 31, 33, stl[2])
    c.rect(36, 33, 39, 36, kur[1])
    c.hline(36, 38, 33, stl[4])
    c.px(37, 34, cha[7])             # brass keyhole plate
    c.px(37, 35, org[4])

    return c


# ---------------------------------------------------------------------------
# 3. se-w01-gov-sign (3x2 = 48x32, Class A)
# 죄인 현상 수배 목판 고지판(닌소우가키)
# Weathered timber street board posted with woodblock-printed wanted sketches and seals.
# ---------------------------------------------------------------------------
def make_gov_sign() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kaw = R["kawara"]
    stn = R["stone"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    ink = R["ink"]
    red = R["red"]
    mapl = R["maple"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadows around twin stone-footed timber posts
    c.rect(4, 28, 13, 30, asp[0])
    c.rect(34, 28, 43, 30, asp[0])
    c.hline(12, 35, 29, asp[1])      # subtle board drop shadow on ground

    # --- 1) Twin Timber Support Legs & Granite Collar Footings (y=22..29) ---
    for px0 in (6, 37):
        # Vertical timber post
        c.rect(px0 + 1, 9, px0 + 3, 26, dwd[2])
        c.vline(px0 + 1, 9, 26, wod[4])
        # Carved granite foundation collar block (tsuka-ishi, y=25..29)
        c.rect(px0, 25, px0 + 4, 29, stn[1])
        c.hline(px0, px0 + 3, 25, stn[5])
        c.rect(px0 + 1, 26, px0 + 3, 28, stn[3])

    # Lower horizontal stretcher brace between posts (x=10..37, y=24..25)
    c.hline(10, 37, 24, wod[3])
    c.hline(10, 37, 25, dwd[1])

    # --- 2) Weathered Cedar Placard Backing Board (x=5..42, y=9..23) ---
    c.rect(5, 9, 42, 23, dwd[0])
    c.frame(5, 9, 42, 23, dwd[2])
    c.rect(6, 10, 41, 22, wod[3])
    # Horizontal weathered cedar plank seams & grain
    for py in (13, 17, 20):
        c.hline(6, 41, py, wod[2])
    for px in range(7, 41, 4):
        c.px(px, 11, ced[3])
        c.px(px + 1, 18, ced[3])
    # Wrought-iron corner brackets on noticeboard frame
    for bx, by in ((5, 10), (42, 10), (5, 22), (42, 22)):
        c.px(bx, by, stl[4])

    # --- 3) Three Woodblock-Printed Ninsougaki (Wanted Posters) & Official Red Seals ---
    # Poster A (Left, x=8..17, y=11..21): Wanted Ronin Sketch on Kinari Washi
    c.rect(8, 11, 17, 21, kin[4])
    c.hline(8, 17, 11, kin[5])
    c.vline(17, 12, 21, kin[2])
    # Woodblock sumi portrait of topknot ronin suspect (x=10..14, y=13..19)
    c.hline(11, 13, 12, ink[0])      # chonmage topknot
    c.rect(11, 13, 13, 14, ink[0])   # hair
    c.rect(11, 15, 13, 17, crm[5])   # face
    c.px(11, 15, ink[1])             # fierce brow/eyes
    c.px(13, 15, ink[1])
    c.hline(10, 14, 18, ink[1])      # kimono collar shoulders
    c.hline(9, 15, 19, ink[0])
    # Vertical brush text & cinnabar magistrate stamp
    c.vline(15, 12, 17, ink[1])
    c.rect(15, 18, 16, 19, red[3])

    # Poster B (Center, x=19..29, y=10..21): Fresh White High-Reward Bandit Notice
    c.rect(19, 10, 29, 21, whi[5])
    c.hline(19, 28, 10, whi[6])
    c.vline(29, 11, 21, crm[3])
    # Bold header bar & bandit bust sketch
    c.hline(21, 27, 11, ink[0])
    c.rect(22, 13, 24, 14, ink[0])   # unruly hair
    c.rect(22, 15, 24, 17, crm[6])   # face
    c.px(22, 16, ink[0])
    c.px(24, 16, ink[0])
    c.hline(21, 25, 18, ink[1])      # shoulders
    c.hline(21, 25, 19, ink[2])
    # Vertical reward kanji columns & double red Bugyosho seal
    for ty in (13, 15, 17):
        c.px(27, ty, ink[1])
        c.px(20, ty + 1, ink[2])
    c.rect(26, 18, 27, 19, red[3])
    c.px(26, 18, red[4])

    # Poster C (Right, x=31..39, y=12..20): Aged Yellowed Edict Sheet with Torn Corner
    c.rect(31, 12, 39, 20, yel[4])
    c.hline(31, 38, 12, yel[5])
    c.px(39, 20, wod[3])             # weathered torn bottom-right corner
    for cx in (33, 35, 37):
        for cy in range(13, 19):
            if (cx + cy) % 2 == 1:
                c.px(cx, cy, ink[1])
    c.rect(32, 17, 33, 18, mapl[3])  # aged red stamp

    # --- 4) Overhanging 3/4 Pitched Kawara Tile Rain-Hood Roof (x=2..45, y=2..9) ---
    # Deep eave cast shadow across top of noticeboard (y=9..10)
    c.hline(5, 42, 9, dwd[0])
    c.hline(6, 41, 10, dwd[1])

    # Roof silhouette & ibushi-kawara grey tile slope (y=2..8)
    c.hline(4, 43, 2, kaw[1])
    c.hline(4, 43, 3, kaw[6])        # sunlit cylindrical ridge beam (mune)
    c.hline(3, 44, 4, kaw[4])
    c.rect(2, 5, 45, 7, kaw[3])
    # Crisp vertical marugawara tile ribs lit from top-left
    for tx in range(4, 44, 3):
        c.vline(tx, 4, 7, kaw[5] if tx < 34 else kaw[4])
        c.vline(tx + 1, 5, 7, kaw[1])
        c.px(tx, 8, kaw[6])          # white/silver eave round tile end-cap (nokimaru)
    # Dark roof eave fascia lip & end caps
    c.hline(2, 45, 8, kaw[1])
    for tx in range(4, 44, 3):
        c.px(tx, 8, kaw[5])
    c.rect(3, 2, 4, 4, kaw[5])       # left ridge end-tile (onigawara)
    c.rect(43, 2, 44, 4, kaw[3])     # right ridge end-tile

    return c


# ---------------------------------------------------------------------------
# 4. se-w01-gov-safe (2x2 = 32x32, Class A)
# 고반 금화 보관 쇠테 두른 센료바코 금고
# Heavy iron-bound Edo thousand-ryo gold coin chest with brass lockplate and gold glint.
# ---------------------------------------------------------------------------
def make_gov_safe() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    stl = R["steel"]
    kur = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath heavy Senryobako chest & loose koban coins
    c.rect(3, 27, 29, 29, asp[0])
    c.hline(5, 28, 30, asp[1])

    # --- 1) Wrought-Iron Side Carrying Bail Rings (x=2..3 and x=28..29, y=18..22) ---
    c.vline(2, 19, 22, stl[4])
    c.px(3, 18, stl[5])
    c.px(3, 22, stl[1])
    c.vline(29, 19, 22, stl[2])
    c.px(28, 18, stl[3])
    c.px(28, 22, kur[0])

    # --- 2) Heavy Keyaki Hardwood Senryobako Chest Body (x=4..27, y=7..27) ---
    c.rect(4, 7, 27, 27, kur[0])

    # 3/4 Top Lid Plane (x=5..26, y=8..14) slightly propped open 2px at front to reveal Koban gold!
    c.rect(5, 8, 26, 13, cha[3])
    c.hline(5, 24, 8, cha[5])        # warm top-left lit polished zelkova grain
    c.hline(6, 25, 10, cha[4])
    c.hline(6, 25, 12, wod[3])

    # Thick Wrought-Iron Lid Straps & Corner Plates across 3/4 Top Plane
    # Perimeter iron rim around lid
    c.frame(4, 7, 27, 14, stl[1])
    c.hline(5, 25, 7, stl[4])        # sunlit top rear iron edge
    c.vline(4, 8, 13, stl[4])        # sunlit left iron edge
    c.hline(5, 26, 14, stl[5])       # crisp front lid iron lip
    # Twin transverse iron bands crossing the top lid (x=8..9 and x=22..23)
    for bx in (8, 22):
        c.rect(bx, 7, bx + 1, 14, stl[2])
        c.vline(bx, 8, 13, stl[4])
        c.px(bx, 9, stl[6])          # bright rivet stud
        c.px(bx, 12, stl[6])

    # --- 3) Gleaming Interior Slot Packed with Oval Edo Koban Gold Coins (y=15..16) ---
    c.rect(5, 15, 26, 16, dwd[0])
    # Stacked oval golden Koban coins glinting inside the cracked-open treasury lid!
    koban_row = [
        (7, 15, org[4]), (8, 15, cha[7]), (9, 15, yel[5]), (10, 15, org[5]),
        (12, 15, cha[7]), (13, 15, yel[5]), (14, 15, yel[5]), (15, 15, org[5]),
        (17, 15, org[5]), (18, 15, yel[5]), (19, 15, cha[7]), (20, 15, org[4]),
        (22, 15, cha[7]), (23, 15, yel[5]), (24, 15, org[4]),
        (8, 16, org[3]), (9, 16, org[5]), (13, 16, org[5]), (14, 16, cha[7]),
        (18, 16, org[4]), (19, 16, org[5]), (23, 16, org[4]),
    ]
    for kx, ky, kc in koban_row:
        c.px(kx, ky, kc)

    # --- 4) Front Reinforced Hardwood & Iron-Bound Chest Face (x=4..27, y=17..27) ---
    c.rect(5, 17, 26, 26, cha[2])
    c.hline(5, 26, 17, cha[4])       # lit wood rim below coin slot
    c.hline(5, 26, 22, dwd[2])       # subtle keyaki grain shadow
    # Heavy vertical & bottom wrought-iron corner/rib straps on front face
    c.vline(4, 15, 27, stl[3])
    c.vline(5, 17, 27, stl[1])
    c.vline(26, 17, 27, stl[1])
    c.vline(27, 15, 27, kur[0])
    c.hline(4, 27, 27, kur[1])
    c.hline(5, 26, 26, stl[2])
    for bx in (8, 22):
        c.rect(bx, 17, bx + 1, 26, stl[1])
        c.vline(bx, 17, 26, stl[3])
        for ry in (18, 21, 25):
            c.px(bx, ry, stl[5])     # front iron rivets

    # Bold sumi treasury mark ("千") painted on front-left wood panel (x=10..11, y=19..23)
    c.hline(10, 11, 19, ink[0])
    c.hline(10, 11, 21, ink[0])
    c.vline(11, 19, 23, ink[0])

    # --- 5) Ornate Engraved Brass Maekanagu Lockplate & Hasp (x=13..18, y=15..23) ---
    c.rect(13, 18, 18, 23, org[4])
    c.frame(13, 18, 18, 23, cha[6])
    c.hline(13, 17, 18, yel[5])      # bright brass top glint
    c.vline(13, 18, 22, cha[7])
    # Brass hinged hasp tongue dropping from lid over lockplate (x=15..16, y=14..21)
    c.rect(15, 14, 16, 20, cha[7])
    c.px(15, 15, yel[5])
    c.px(15, 21, ink[0])             # dark keyhole slot

    # --- 6) Two Loose Oval Edo Koban Gold Coins Glinting at Front-Right Floor (x=24..29, y=25..28) ---
    # Coin 1 (angled oval stamped gold ryo)
    c.rect(25, 26, 28, 27, org[5])
    c.hline(25, 27, 26, yel[5])
    c.px(26, 27, cha[7])
    c.px(28, 28, org[3])
    # Coin 2 overlapping slightly behind
    c.rect(27, 24, 29, 25, cha[7])
    c.px(27, 24, yel[5])

    return c


# ---------------------------------------------------------------------------
# 5. se-w01-gov-arch (3x3 = 48x48, Class A)
# 호적·세금 두루마리 꽂힌 관청 서류 선반
# Tall dark timber official archive shelf stuffed with tied tax scrolls and wood ledgers.
# ---------------------------------------------------------------------------
def make_gov_arch() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    ink = R["ink"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow beneath tall archive cabinet
    c.rect(4, 44, 43, 46, asp[0])
    c.hline(6, 41, 47, asp[1])

    # --- 1) Tall Dark-Timber Bugyosho Archive Cabinet Shell (x=4..43, y=4..44) ---
    c.rect(4, 4, 43, 44, dwd[0])

    # 3/4 Top Cabinet Roof Plane (x=5..42, y=5..9)
    c.rect(5, 5, 42, 8, dwd[3])
    c.hline(5, 40, 5, wod[4])        # sunlit top-left rear bevel
    c.vline(5, 5, 8, wod[4])
    c.hline(5, 42, 9, wod[5])        # crisp front cornice edge

    # Sealed wooden archive box & spare tied tax scrolls resting on cabinet top (y=2..7)
    # Wooden box on top-left (x=8..18, y=2..7)
    c.rect(8, 2, 18, 7, dwd[1])
    c.rect(9, 3, 17, 4, ced[4])      # box lid top
    c.rect(9, 5, 17, 6, ced[2])      # box front
    c.vline(13, 3, 6, red[3])        # red sealing cord
    # Two rolled scrolls on top-right (x=28..38, y=4..7)
    c.rect(28, 5, 37, 6, kin[4])
    c.hline(28, 36, 4, whi[6])
    c.px(27, 5, red[3])              # scroll spindle tip
    c.vline(32, 4, 6, red[3])        # red silk tie

    # Outer side stiles (x=4..6 and x=41..43, y=9..44) & vertical bay dividers (x=17..18, x=29..30)
    c.vline(5, 9, 43, wod[4])
    c.vline(6, 10, 43, dwd[2])
    c.vline(41, 10, 43, dwd[2])
    c.vline(42, 9, 43, dwd[1])

    # Horizontal shelf planks at y=19..20, y=29..30, y=38..39
    for sy in (19, 29, 38):
        c.hline(5, 42, sy, wod[4])
        c.hline(5, 42, sy + 1, dwd[1])

    # Vertical bay dividers across the 3 open scroll-cubby tiers (y=10..38)
    for vx in (17, 29):
        c.vline(vx, 10, 38, wod[3])
        c.vline(vx + 1, 10, 38, dwd[1])

    # Dark recessed cubby interiors
    cubby_x = [(7, 16), (19, 28), (31, 40)]
    cubby_y = [(10, 18), (21, 28), (31, 37)]
    for x0, x1 in cubby_x:
        for y0, y1 in cubby_y:
            c.rect(x0, y0, x1, y1, kur[0])

    # Helper: paint end-on rolled makimono scroll cluster inside a cubby
    def draw_scroll_end(cx: int, cy: int, paper_hi: tuple[int, int, int, int], paper_sh: tuple[int, int, int, int], core: tuple[int, int, int, int]) -> None:
        c.rect(cx, cy, cx + 2, cy + 2, paper_sh)
        c.px(cx, cy, paper_hi)
        c.px(cx + 1, cy, paper_hi)
        c.px(cx, cy + 1, paper_hi)
        c.px(cx + 1, cy + 1, core)

    # --- 2) Tier 1 (Upper, y=10..18): Dense Rolled Census & Tax Scrolls + Hanging Fuda Tags ---
    # Bay 1-L (x=7..16): 2 rows of rolled kinari/white scrolls with dangling wooden tags
    for sx, sy, col_a, col_b, cor in (
        (7, 15, whi[6], crm[4], red[3]), (10, 15, kin[5], kin[3], ink[0]), (13, 15, yel[5], yel[3], red[2]),
        (8, 12, crm[6], kin[3], nav[2]), (11, 12, whi[6], crm[3], red[3]), (14, 12, kin[5], kin[2], cha[5]),
    ):
        draw_scroll_end(sx, sy, col_a, col_b, cor)
    # Tiny white paper classification fuda tags hanging over shelf edge!
    c.vline(9, 18, 20, whi[6])
    c.vline(14, 18, 19, yel[5])

    # Bay 1-M (x=19..28): Standing Indigo Daicho Census Books + Scroll Stack
    for bx, col_b in ((19, nav[2]), (21, nav[3]), (23, blu[2])):
        c.rect(bx, 11, bx + 1, 18, col_b)
        c.px(bx, 12, whi[6])         # spine label
        c.px(bx, 13, whi[5])
    draw_scroll_end(25, 15, whi[6], crm[4], red[3])
    draw_scroll_end(25, 12, yel[5], yel[3], ink[0])

    # Bay 1-R (x=31..40): Pyramid of Tied Tax Scrolls
    for sx, sy, core_c in ((31, 15, red[3]), (34, 15, nav[2]), (37, 15, red[3]), (32, 12, cha[6]), (36, 12, red[2])):
        draw_scroll_end(sx, sy, whi[6], kin[3], core_c)
    c.vline(35, 18, 20, whi[6])

    # --- 3) Tier 2 (Middle, y=21..28): Wooden Kifuda Tax Plaques, Bound Ledgers & Scrolls ---
    # Bay 2-L (x=7..16): Horizontal stack of flat bound rice-tax ledgers & seal case
    c.rect(7, 25, 13, 28, kin[4])
    c.hline(7, 13, 26, nav[2])
    c.rect(8, 22, 13, 24, whi[5])
    c.hline(8, 13, 22, nav[3])
    c.vline(10, 22, 24, red[3])      # crimson tie ribbon
    c.rect(14, 23, 16, 28, cha[5])   # upright cedar ledger box
    c.vline(14, 23, 28, cha[7])

    # Bay 2-M (x=19..28): Dense honeycomb of 6 rolled land-survey scrolls
    for sx in (19, 22, 25):
        draw_scroll_end(sx, 25, crm[6], kin[3], red[3] if sx != 22 else ink[0])
        draw_scroll_end(sx, 22, yel[5] if sx == 22 else whi[6], kin[2], nav[2])
    c.vline(23, 28, 30, whi[6])      # dangling tag

    # Bay 2-R (x=31..40): Upright Wooden Kifuda Registry Tablets & Indigo Books
    for kx in (31, 33, 35):
        c.rect(kx, 22, kx + 1, 28, ced[4] if kx != 33 else cha[6])
        c.px(kx, 24, ink[1])
        c.px(kx, 26, ink[1])
    c.rect(37, 21, 39, 28, nav[2])
    c.vline(38, 22, 25, whi[6])

    # --- 4) Tier 3 (Lower, y=31..37): Heavy Bundled Archive Folders & Sealed Scroll Cases ---
    # Bay 3-L (x=7..16): Standing indigo & brown magistrate folders
    for fx, fc in ((7, nav[2]), (9, dwd[4]), (11, nav[3]), (13, blu[2]), (15, cha[4])):
        c.rect(fx, 31, fx + 1, 37, fc)
        c.px(fx, 33, whi[5])

    # Bay 3-M (x=19..28): Tied heavy white packet bundles (tsutsumi) with red seal marks
    c.rect(19, 34, 27, 37, kin[4])
    c.rect(20, 31, 27, 33, whi[5])
    c.vline(23, 31, 37, red[3])
    c.px(24, 32, red[4])

    # Bay 3-R (x=31..40): Rolled map tubes
    for sx in (31, 34, 37):
        draw_scroll_end(sx, 34, whi[6], crm[3], red[3])
    draw_scroll_end(33, 31, yel[5], cha[5], ink[0])

    # --- 5) Bottom Base Drawers with Wrought-Iron Warabite Pulls (y=40..44) ---
    for dx0, dx1 in ((7, 17), (19, 28), (30, 40)):
        c.rect(dx0, 40, dx1, 43, dwd[2])
        c.frame(dx0, 40, dx1, 43, dwd[3])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 41, stl[5])
        c.px(mx, 42, kur[0])
    # Brass corner reinforcement plates at bottom corners
    c.rect(4, 42, 6, 44, stl[3])
    c.rect(41, 42, 43, 44, stl[2])

    return c


# ---------------------------------------------------------------------------
# 6. se-w01-gov-lnt (1x3 = 16x48, Class A)
# '어용(御用)' 붉은 글자 포졸 초롱 거치대
# Tall wooden patrol post suspending a glowing white paper goyou lantern with red band.
# ---------------------------------------------------------------------------
def make_gov_lnt() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    crm = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    cha = R["cha"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath patrol lantern stand
    c.rect(1, 44, 14, 46, asp[0])
    c.hline(3, 12, 47, asp[1])

    # --- 1) Weighted Stone-and-Timber Crossed Base Stand (x=1..13, y=38..45) ---
    # Granite ballast stone block (x=2..11, y=41..45)
    c.rect(2, 41, 11, 45, stn[1])
    c.hline(2, 10, 41, stn[5])       # 3/4 top stone highlight
    c.rect(3, 42, 10, 44, stn[3])
    # Crossed dark-cedar base sills & diagonal knee brace
    c.rect(1, 43, 12, 44, dwd[2])
    c.hline(1, 11, 43, wod[4])
    c.line(5, 36, 9, 42, wod[3])     # angled lower timber brace
    c.line(5, 37, 8, 42, dwd[2])

    # --- 2) Tall Upright Dark-Timber Patrol Post & Hanging Arm (x=3..14, y=3..43) ---
    # Vertical post (x=3..5, y=3..43)
    c.vline(3, 3, 43, wod[5])        # sunlit left timber arris
    c.vline(4, 3, 43, wod[3])
    c.vline(5, 3, 43, dwd[1])
    # Iron post bands
    for by in (8, 29, 39):
        c.hline(3, 5, by, stl[4])

    # Coiled Patrol Arrest Rope & Wooden Hyoshigi Clappers Hung on Side Peg (x=5..8, y=30..35)
    c.px(6, 30, wod[5])              # wooden peg
    c.rect(6, 31, 7, 34, cha[6])     # coiled tan hemp torinawa rope
    c.px(6, 31, yel[4])
    c.px(7, 33, cha[4])
    c.px(7, 35, red[3])              # red duty tassel tip

    # Top horizontal gallows arm (x=2..14, y=4..6) & diagonal corner strut
    c.rect(2, 4, 14, 5, dwd[2])
    c.hline(2, 13, 4, ced[5])        # sunlit top arm plane
    c.line(5, 9, 9, 5, wod[4])       # diagonal brace strut
    c.line(5, 10, 10, 5, dwd[2])

    # Small pitched wooden rain-hood canopy above lantern (x=6..14, y=6..8)
    c.hline(7, 13, 6, wod[4])
    c.hline(6, 14, 7, dwd[2])
    c.hline(6, 14, 8, kur[0])
    # Wrought-iron suspension hook & bail wire (x=10, y=8..11)
    c.px(10, 9, stl[5])
    c.hline(9, 11, 10, stl[3])

    # --- 3) Glowing White Paper Goyou-Chochin ('御用') Lantern (x=6..14, y=11..27) ---
    # Top & bottom black-lacquered wooden lantern collars (x=8..12)
    c.rect(8, 11, 12, 12, kur[1])
    c.hline(8, 11, 11, kur[4])
    c.rect(8, 26, 12, 27, kur[0])
    c.hline(8, 11, 26, kur[3])
    c.px(10, 28, cha[6])             # tiny brass bottom ring

    # Plump ribbed oval washi paper body (x=6..14, y=13..25) glowing from internal candle
    for ly in range(13, 26):
        x_l = 7 if ly in (13, 25) else 6
        x_r = 13 if ly in (13, 25) else 14
        for lx in range(x_l, x_r + 1):
            if lx in (x_l, x_r):
                col = crm[3] if lx == x_r else crm[5]
            elif 9 <= lx <= 11 and 17 <= ly <= 21:
                col = yel[5]         # warm inner candle core radiance
            elif 8 <= lx <= 12 and 15 <= ly <= 23:
                col = whi[6]
            else:
                col = crm[6]
            # Subtle horizontal bamboochochin ribs every 3px
            if ly in (16, 19, 22) and lx not in (x_l, x_r):
                col = yel[4] if 9 <= lx <= 11 else crm[4]
            c.px(lx, ly, col)

    # Warm amber candle-heart glow hint behind center strokes
    c.px(10, 19, org[5])

    # Signature Edo Machikata Red Goyou Bands at top (y=13..14) and bottom (y=24..25)
    c.hline(7, 13, 13, red[3])
    c.hline(7, 11, 13, red[4])
    c.hline(6, 14, 14, red[2])
    c.hline(6, 14, 24, red[3])
    c.hline(7, 13, 25, red[2])

    # Bold vertical calligraphy crest for 「御用」 (Goyou) on front paper face (x=9..11, y=15..22)
    # Upper character 「御」 suggestion (y=15..18)
    c.px(9, 15, ink[0])
    c.hline(10, 11, 15, red[2])
    c.vline(9, 16, 18, ink[0])
    c.hline(10, 11, 17, ink[0])
    c.px(11, 18, ink[1])
    # Lower character 「用」 suggestion (y=20..22)
    c.frame(9, 20, 11, 22, ink[0])
    c.px(10, 21, red[3])

    return c


# ---------------------------------------------------------------------------
# 7. se-w01-gov-jitt (3x2 = 48x32, Class A)
# 포졸 짓테(십수)·포승줄·등불 장비 탁자
# Guardhouse timber desk displaying iron jitte truncheons, hemp arrest ropes, and lamp.
# ---------------------------------------------------------------------------
def make_gov_jitt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]
    kur = R["kuro"]
    nav = R["navy"]
    red = R["red"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground shadows under 4 guardhouse table legs & lower stretcher
    c.rect(3, 27, 44, 29, asp[0])
    c.hline(6, 41, 30, asp[1])

    # --- 1) Guardhouse Timber Desk Legs, Stretchers & Drawer Apron (x=3..44, y=6..28) ---
    # Rear & front square timber legs
    for lx in (4, 41):
        c.rect(lx, 19, lx + 2, 28, dwd[1])
        c.vline(lx, 19, 28, wod[4])
        c.px(lx + 1, 28, dwd[0])
    # Lower side/cross stretcher bar visible between legs (y=25..26)
    c.hline(7, 40, 25, wod[3])
    c.hline(7, 40, 26, dwd[1])
    # Clear floor gap between stretcher and front apron (y=24)
    # Front drawer apron fascia (x=5..42, y=20..23)
    c.rect(5, 20, 42, 23, dwd[2])
    c.hline(5, 42, 23, dwd[0])
    for dx0, dx1 in ((7, 22), (25, 40)):
        c.frame(dx0, 20, dx1, 22, dwd[3])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 1, mx + 1, 21, stl[5])  # iron drawer pull

    # --- 2) 3/4 Top Plank Tabletop (x=3..44, y=6..19) ---
    c.rect(3, 6, 44, 19, dwd[0])
    c.rect(4, 7, 43, 18, wod[3])
    c.hline(4, 42, 7, ced[5])        # top-left lit rear plank bevel
    c.vline(4, 7, 18, ced[4])        # sunlit left edge
    for py in (10, 14):
        c.hline(4, 43, py, wod[2])   # horizontal cedar plank seams
        c.hline(4, 38, py + 1, wod[4])
    c.hline(3, 44, 19, ced[5])       # crisp front tabletop lip

    # --- 3) Left Prop: Indigo Cloth Pad & Paired Forged-Iron Jitte Truncheons (x=6..21, y=8..17) ---
    # Dark indigo inspection cloth mat
    c.rect(6, 9, 20, 17, nav[1])
    c.frame(6, 9, 20, 17, nav[2])
    c.hline(6, 19, 9, nav[3])

    # Upper Jitte #1 (pointing right, x=7..19, y=10..12) with crimson officer tassel (akafusa)
    # Trailing crimson tassel cord on left (x=7..8, y=11..13)
    c.px(7, 12, red[4])
    c.px(6, 13, red[3])
    c.px(7, 13, red[2])
    c.px(8, 11, cha[7])              # brass swivel ring (kan)
    # Cord-wrapped grip (tsuka, x=9..11)
    c.hline(9, 11, 11, kur[2])
    c.px(10, 11, whi[5])
    # Signature curved iron sword-catching hook tine (kagi, x=12..14, y=9..10)
    c.px(12, 10, stl[5])
    c.hline(13, 14, 9, stl[6])
    # Gleaming forged steel hexagonal shaft (x=12..19, y=11)
    c.hline(12, 19, 11, stl[5])
    c.hline(12, 18, 12, kur[0])
    c.px(19, 11, stl[6])             # polished steel tip

    # Lower Jitte #2 (pointing left/angled, x=8..19, y=14..16)
    c.hline(8, 14, 15, stl[4])       # steel shaft
    c.px(8, 15, stl[6])
    c.px(14, 14, stl[5])             # upward kagi hook
    c.hline(13, 14, 13, stl[5])
    c.hline(15, 17, 15, kur[2])      # grip
    c.px(18, 15, cha[6])
    c.hline(18, 19, 16, red[3])      # crimson silk tassel

    # --- 4) Center Prop: Coiled Hemp Arrest Ropes (Torinawa) & Hyoshigi Clappers (x=22..32, y=8..17) ---
    # Bundle 1: Tan braided hemp arrest rope coil (x=23..28, y=10..16)
    c.rect(23, 11, 28, 16, dwd[1])
    c.rect(23, 10, 28, 15, cha[5])
    for rx in range(23, 29):
        c.px(rx, 10, yel[5] if rx % 2 == 0 else cha[7])
        c.px(rx, 12, cha[7] if rx % 2 == 1 else cha[5])
        c.px(rx, 14, cha[6] if rx % 2 == 0 else cha[4])
    c.vline(25, 10, 15, red[3])      # red leather keeper strap around coil

    # Bundle 2: Crimson-dyed senior officer arrest cord (hayanawa) + hardwood clappers (x=29..32, y=9..16)
    c.rect(29, 13, 32, 16, red[2])
    c.hline(29, 31, 13, red[4])
    c.px(30, 14, cha[7])
    # Pair of polished oak hyoshigi night-watch clapper sticks (x=29..32, y=9..11)
    c.hline(29, 32, 9, ced[6])
    c.hline(29, 32, 11, cha[6])

    # --- 5) Right Prop: Portable Wooden Guard Box-Lantern (Gando / Te-andon, x=34..42, y=3..17) ---
    c.hline(35, 42, 17, dwd[1])      # lantern base shadow
    # Arched wooden top carrying handle (x=36..40, y=3..5)
    c.hline(36, 40, 3, wod[5])
    c.vline(36, 4, 5, wod[4])
    c.vline(40, 4, 5, dwd[2])
    # Square darkwood lantern cage frame (x=34..42, y=6..16)
    c.rect(34, 6, 42, 16, dwd[1])
    c.hline(34, 41, 6, wod[4])       # 3/4 top lid bevel
    c.hline(34, 42, 16, kur[0])
    # Glowing warm amber washi paper window panes (x=35..41, y=8..14)
    c.rect(35, 8, 41, 14, yel[5])
    c.rect(36, 9, 40, 13, whi[6])
    c.rect(37, 10, 39, 12, org[5])   # warm flame core
    c.px(38, 11, yel[5])
    # Delicate wooden lattice crossbars over glowing window
    c.vline(38, 8, 14, dwd[2])
    c.hline(35, 41, 11, dwd[2])
    # Red Goyou crest dot on side pane
    c.px(36, 10, red[3])
    c.px(40, 10, red[3])

    return c


# ---------------------------------------------------------------------------
# 8. se-w01-gov-drum (2x3 = 32x48, Class A)
# 시각·화재 알리는 야구라 경보 북대
# Elevated square timber lookout frame holding a town watch drum and bronze gong.
# ---------------------------------------------------------------------------
def make_gov_drum() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kaw = R["kawara"]
    stn = R["stone"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    crm = R["cream"]
    kin = R["kinari"]
    kur = R["kuro"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadows under 4 granite corner piers & ladder base
    c.rect(3, 44, 28, 46, asp[0])
    c.hline(6, 25, 47, asp[1])

    # --- 1) Four Tapered Yagura Timber Tower Legs, Stone Piers & X-Bracing (y=26..45) ---
    # Rear legs (inset slightly for 3/4 depth: x=7..8 and x=23..24, y=27..42)
    c.rect(7, 27, 8, 42, dwd[1])
    c.rect(23, 27, 24, 42, dwd[0])
    c.rect(6, 41, 9, 43, stn[2])     # rear left granite pier
    c.rect(22, 41, 25, 43, stn[1])   # rear right granite pier

    # Diagonal X-brace struts across lower tower frame (x=6..25, y=28..42)
    c.line(6, 29, 25, 41, dwd[3])
    c.line(25, 29, 6, 41, dwd[2])
    c.hline(6, 25, 35, wod[3])       # mid horizontal tie girt

    # Front corner tower posts (x=4..6 and x=25..27, y=9..44)
    for lx0, lit in ((4, True), (25, False)):
        c.rect(lx0, 9, lx0 + 2, 43, dwd[2])
        c.vline(lx0, 9, 43, wod[4] if lit else wod[3])
        c.vline(lx0 + 2, 9, 43, dwd[0])
        # Carved granite foundation pier block (y=42..45)
        c.rect(lx0 - 1, 42, lx0 + 3, 45, stn[1])
        c.hline(lx0 - 1, lx0 + 2, 42, stn[5] if lit else stn[4])
        c.rect(lx0, 43, lx0 + 2, 44, stn[3])

    # Steep Wooden Watchman Ladder Leaning Up Center-Front (x=13..18, y=26..45)
    c.vline(13, 26, 45, ced[5])      # left ladder rail
    c.vline(14, 26, 45, dwd[2])
    c.vline(17, 26, 45, ced[4])      # right ladder rail
    c.vline(18, 26, 45, dwd[1])
    for ry in range(28, 45, 3):
        c.hline(14, 17, ry, ced[5])  # wooden rungs

    # --- 2) Elevated 3/4 Lookout Deck Platform & Safety Railing (x=3..28, y=20..27) ---
    # Deck floor planks (y=24..27)
    c.rect(4, 24, 27, 27, dwd[1])
    c.rect(5, 24, 26, 25, ced[4])    # sunlit 3/4 deck surface
    for px in range(6, 26, 3):
        c.vline(px, 24, 25, wod[3])
    c.hline(3, 28, 26, wod[5])       # front deck joist beam
    c.hline(3, 28, 27, dwd[0])

    # Waist-high perimeter lookout railing (y=20..23) with center opening for ladder
    c.hline(4, 12, 20, ced[5])
    c.hline(19, 27, 20, ced[4])
    c.hline(4, 12, 21, dwd[2])
    c.hline(19, 27, 21, dwd[2])
    for rx in (8, 11, 20, 23):
        c.vline(rx, 21, 24, wod[3])

    # --- 3) Suspended Toki-Daiko Watch Drum & Bronze Fire-Alarm Gong (y=10..23) ---
    # Overhead suspension crossbeam under roof (x=5..26, y=10)
    c.hline(5, 26, 10, dwd[2])

    # Left-Center: Barrel-Bodied Toki-Daiko Watch Drum (x=7..18, y=12..21)
    # Rope slings suspending drum from beam
    c.vline(9, 10, 12, cha[6])
    c.vline(15, 10, 12, cha[5])
    # Crimson-lacquered barrel side visible on left/top in 3/4 view (x=7..13, y=12..21)
    c.ellipse(11.0, 16.5, 4.2, 4.5, mapl[1])
    c.ellipse(10.5, 16.2, 3.6, 3.9, red[2])
    c.px(8, 14, red[4])              # sunlit lacquer barrel sheen
    c.px(9, 13, red[4])
    # Taut circular cream hide drumhead facing 3/4 front-right (cx=13.5, cy=16.8, rx=3.8, ry=4.2)
    c.ellipse(13.5, 16.8, 4.0, 4.3, kur[1])   # black iron tack rim
    c.ellipse(13.5, 16.8, 3.2, 3.5, crm[6])   # taut cowhide head
    c.px(12, 14, whi_c := R["white"][6])
    c.px(13, 14, whi_c)
    # Brass byo tack studs around drumhead rim
    for tx, ty in ((13, 13), (16, 14), (17, 17), (15, 20), (11, 19), (10, 16)):
        c.px(tx, ty, cha[7])
    # Traditional black mitsudomoe swirl crest in center of drumhead (x=13..14, y=16..17)
    c.px(13, 16, kur[0])
    c.px(14, 17, kur[0])
    c.px(13, 17, crm[4])
    # Wooden bachi drumstick resting in front cradle (x=9..12, y=22)
    c.hline(9, 12, 22, ced[6])

    # Right: Suspended Patinated Bronze Fire-Alarm Gong / Hansho Disc (x=20..24, y=11..18)
    c.vline(22, 10, 12, cha[5])      # hanging cord
    c.ellipse(22.0, 15.5, 2.5, 2.8, cha[4])
    c.ellipse(22.0, 15.5, 1.8, 2.0, org[4])
    c.px(21, 14, yel[5])             # bright bronze specular gleam
    c.px(22, 15, cha[7])             # central strike boss

    # --- 4) Pitched 3/4 Kawara-Tiled Watchtower Canopy Roof (x=2..29, y=2..9) ---
    c.hline(8, 23, 2, kaw[1])
    c.hline(7, 24, 3, kaw[6])        # sunlit ridge beam
    c.rect(6, 2, 7, 3, kaw[5])       # left onigawara ridge finial
    c.rect(24, 2, 25, 3, kaw[4])     # right onigawara ridge finial
    c.hline(5, 26, 4, kaw[4])
    c.hline(4, 27, 5, kaw[3])
    c.hline(3, 28, 6, kaw[3])
    c.hline(2, 29, 7, kaw[2])
    # Vertical tile ribs & silver-grey nokimaru eave caps
    for tx in range(4, 28, 3):
        c.vline(tx, 4, 7, kaw[5] if tx < 20 else kaw[4])
        c.px(tx + 1, 6, kaw[1])
        c.px(tx, 8, kaw[6])
    c.hline(2, 29, 8, kaw[1])
    for tx in range(4, 28, 3):
        c.px(tx, 8, kaw[5])
    c.hline(4, 27, 9, dwd[0])        # deep under-eave shadow

    return c


# ---------------------------------------------------------------------------
# 9. se-w01-gov-shld (3x2 = 48x32, Class A)
# 관청 앞 정숙 팻말·나무 방패 거치대
# Tidy wooden rack holding painted order plaques and official iron-tipped staves.
# ---------------------------------------------------------------------------
def make_gov_shld() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    ink = R["ink"]
    red = R["red"]
    cha = R["cha"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow beneath courtyard rack runners
    c.rect(3, 27, 44, 29, asp[0])
    c.hline(6, 41, 30, asp[1])

    # --- 1) Sturdy 3/4 Timber Rack Base Runners & Upright Frame (x=3..44, y=11..28) ---
    # Three transverse timber foot skids (x=4..7, x=23..26, x=40..43, y=24..28)
    for sx0 in (4, 23, 40):
        c.rect(sx0, 24, sx0 + 3, 28, dwd[1])
        c.hline(sx0, sx0 + 2, 24, wod[4])
        c.vline(sx0, 24, 28, wod[3])

    # Rear & front horizontal rack rails connecting skids (y=23..26)
    c.hline(5, 42, 23, wod[3])       # rear lower rail
    c.hline(5, 42, 25, ced[4])       # sunlit front lower rail top
    c.hline(5, 42, 26, dwd[2])

    # Three upright rack stanchions (x=5..6, x=24..25, x=41..42, y=10..26)
    for ux in (5, 24, 41):
        c.vline(ux, 10, 26, wod[4])
        c.vline(ux + 1, 10, 26, dwd[2])
        c.px(ux, 9, ced[5])

    # Mid horizontal slotted stave & shield support bar (x=5..42, y=13..14)
    c.hline(5, 42, 13, ced[4])
    c.hline(5, 42, 14, dwd[2])

    # --- 2) Left Bay: Twin Painted Bugyosho Wooden Buckler Shields (Tate, x=7..22, y=11..25) ---
    for sx0 in (7, 15):
        # Heavy iron-rimmed wooden courtyard shield leaning back slightly in 3/4 view
        c.rect(sx0, 11, sx0 + 6, 25, kur[0])
        c.hline(sx0 + 1, sx0 + 5, 11, stl[4])    # top iron rim
        c.vline(sx0, 12, 24, stl[4])             # sunlit left iron rim
        c.rect(sx0 + 1, 12, sx0 + 5, 24, kur[2])
        # Official Edo Machi-bugyosho white-and-black horizontal识别 bands (y=14..19)
        c.rect(sx0 + 1, 14, sx0 + 5, 15, whi[6])
        c.rect(sx0 + 1, 16, sx0 + 5, 17, kur[1])
        c.rect(sx0 + 1, 18, sx0 + 5, 19, whi[5])
        # Forged steel central boss stud
        c.px(sx0 + 3, 16, cha[7])
        c.px(sx0 + 3, 17, org[4])
        c.px(sx0 + 2, 22, stl[4])
        c.px(sx0 + 4, 22, stl[4])

    # --- 3) Center Elevated Official Seisatsu Order Plaque ("정숙 / 制札", x=18..27, y=2..25) ---
    # Tall square post rising behind middle stanchion (x=22..23, y=13..25)
    c.vline(22, 13, 25, wod[4])
    c.vline(23, 13, 25, dwd[1])
    # Mini pitched darkwood rain-cap roof (x=17..28, y=2..4)
    c.hline(19, 26, 2, dwd[3])
    c.hline(18, 27, 3, wod[4])
    c.hline(17, 28, 4, dwd[0])
    # Crisp hinoki cypress edict plaque board (x=18..27, y=5..13)
    c.rect(18, 5, 27, 13, dwd[2])
    c.rect(19, 5, 26, 12, kin[5])
    c.hline(19, 25, 5, whi[6])
    c.vline(19, 5, 12, whi[6])
    # Bold vertical sumi calligraphy for 「静粛 / 定」 ("Silence / Order") + red seal
    c.hline(21, 24, 6, ink[0])
    c.vline(22, 6, 11, ink[0])
    c.px(21, 8, ink[1])
    c.px(24, 8, ink[1])
    c.px(21, 10, ink[1])
    c.px(24, 11, red[3])             # official vermilion seal mark

    # --- 4) Right Bay: Four Official Iron-Tipped Arrest Staves & Hanging Pass-Tag (x=28..40, y=3..25) ---
    stave_specs = [
        (29, "fork"),   # Sasumata forked catchpole head
        (32, "ring"),   # Ringed iron kanabo/rokushakubo staff
        (35, "spear"),  # Blunted iron-ferrule guard staff
        (38, "ring"),   # Official red-banded checkpoint staff
    ]
    for sx, kind in stave_specs:
        # Polished oak/waxwood vertical shaft resting on lower rail (y=8..25)
        c.vline(sx, 8, 25, ced[5])
        c.vline(sx + 1, 8, 25, dwd[2])
        # Official red lacquer duty band mid-shaft (y=16..17)
        c.hline(sx, sx + 1, 16, red[3])
        c.px(sx, 16, red[4])
        # Bottom iron butt ferrule (ishizuki)
        c.hline(sx, sx + 1, 24, stl[4])

        if kind == "fork":
            # U-shaped forged steel sasumata catchpole fork (y=3..7)
            c.hline(sx - 1, sx + 2, 6, stl[4])
            c.vline(sx - 1, 3, 5, stl[6])
            c.vline(sx + 2, 3, 5, stl[3])
            c.hline(sx, sx + 1, 7, stl[2])
        elif kind == "ring":
            # Forged iron head collar with jingling steel arrest rings (y=3..7)
            c.vline(sx, 3, 7, stl[5])
            c.vline(sx + 1, 4, 7, stl[2])
            c.px(sx - 1, 5, cha[7])  # brass/iron ring left
            c.px(sx + 2, 5, cha[6])  # brass/iron ring right
        else:
            # Heavy octagonal iron-capped staff tip (y=4..7)
            c.vline(sx, 4, 7, stl[6])
            c.vline(sx + 1, 4, 7, stl[3])
            c.px(sx, 3, stl[5])

    # Small wooden official gate-pass tag (monfuda) hanging from right stanchion (x=42..43, y=15..19)
    c.px(42, 15, red[3])
    c.rect(42, 16, 43, 19, ced[5])
    c.px(42, 17, ink[1])

    return c


# ---------------------------------------------------------------------------
# 10. se-w01-gov-grav (4x2 = 64x32, Class C decal)
# 재판 마당 하얀 시라스(백사) 자갈 바닥(바닥)
# Walkable raked pale-white shirasu courthouse gravel courtyard patch.
# ---------------------------------------------------------------------------
def make_gov_grav() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    stn = R["stone"]
    con = R["concrete"]

    # Walkable Class C floor decal: calm, low-contrast raked pale-white O-shirasu (お白洲)
    # courthouse gravel bed bordered by neat flush granite curbstones (nobe-ishi),
    # with softly rounded corner cutouts (strict binary alpha) so characters read clearly on top.

    # --- 1) Pale-White Shirasu Gravel Bed (x=1..62, y=1..30) ---
    for y in range(1, 31):
        for x in range(1, 63):
            # Rounded natural corner pebble feathering
            if (x in (1, 62) and y in (1, 2, 29, 30)) or (x in (2, 61) and y in (1, 30)):
                continue
            c.px(x, y, crm[5])

    # --- 2) Flush Carved Grey Granite Border Curbstones (Top y=1..3, Bottom y=28..30) ---
    for cy0, cy1 in ((1, 3), (28, 30)):
        for y in range(cy0, cy1 + 1):
            for x in range(2, 62):
                if (x in (2, 61) and y in (1, 30)):
                    continue
                if y == cy0:
                    col = stn[5]     # soft sunlit top stone edge
                elif y == cy1:
                    col = stn[3]     # gentle lower stone edge
                else:
                    col = con[4] if (x + y) % 5 != 0 else stn[4]
                c.px(x, y, col)
        # Clean stone block mortar seams every 12px (calm lightness step)
        for jx in (13, 25, 38, 50):
            c.vline(jx, cy0, cy1, stn[3])
            c.vline(jx + 1, cy0, cy1 - 1, stn[5])

    # Left & right flush stone edging strips (x=1..3 and x=60..62, y=4..27)
    for y in range(4, 28):
        c.px(1, y, stn[5])
        c.px(2, y, con[4])
        c.px(3, y, stn[3])
        c.px(60, y, stn[4])
        c.px(61, y, con[4])
        c.px(62, y, stn[3])
    for jy in (11, 20):
        c.hline(1, 3, jy, stn[3])
        c.hline(60, 62, jy, stn[3])

    # --- 3) Calm Raked Pale-White Shirasu Gravel Grooves (x=4..59, y=4..27) ---
    for y in range(4, 28):
        groove = (y - 4) % 3
        for x in range(4, 60):
            h = (x * 7 + y * 13) % 17
            if groove == 0:
                # Sunlit raked gravel crest
                col = whi[5] if h in (0, 5, 11) else crm[6]
            elif groove == 1:
                # Mid pale-white granite pebble slope
                col = crm[5] if h % 4 != 0 else kin[4]
            else:
                # Calm raked gravel trough (gentle contrast for crisp figure-ground readability)
                col = kin[3] if h in (2, 8, 14) else crm[4]
            c.px(x, y, col)

    # --- 4) Twin Flush Granite Petitioner Kneeling Stones (Shirasu-ishi, y=12..19) ---
    # Placed symmetrically at x=16..25 and x=38..47 where suspects/witnesses bow before the Bugyo
    for sx0 in (16, 38):
        # Concentric raked gravel ripple ring around each flush stone
        c.frame(sx0 - 2, 11, sx0 + 11, 20, whi[5])
        c.frame(sx0 - 1, 11, sx0 + 10, 20, kin[3])
        # Flat dressed pale-grey granite kneeling slab
        c.rect(sx0, 12, sx0 + 9, 19, con[4])
        c.hline(sx0, sx0 + 8, 12, stn[5])
        c.vline(sx0, 12, 18, stn[5])
        c.hline(sx0, sx0 + 9, 19, stn[3])
        c.vline(sx0 + 9, 13, 19, stn[3])
        # Subtle speckled granite grain inside slab
        for gy in range(13, 19):
            for gx in range(sx0 + 1, sx0 + 9):
                if (gx * 3 + gy * 5) % 7 == 0:
                    c.px(gx, gy, stn[4])
                elif (gx + gy * 2) % 9 == 0:
                    c.px(gx, gy, con[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w01-gov-desk", 4, 2, "Class A", make_gov_desk),
    ("se-w01-gov-cell", 4, 3, "Class A", make_gov_cell),
    ("se-w01-gov-sign", 3, 2, "Class A", make_gov_sign),
    ("se-w01-gov-safe", 2, 2, "Class A", make_gov_safe),
    ("se-w01-gov-arch", 3, 3, "Class A", make_gov_arch),
    ("se-w01-gov-lnt", 1, 3, "Class A", make_gov_lnt),
    ("se-w01-gov-jitt", 3, 2, "Class A", make_gov_jitt),
    ("se-w01-gov-drum", 2, 3, "Class A", make_gov_drum),
    ("se-w01-gov-shld", 3, 2, "Class A", make_gov_shld),
    ("se-w01-gov-grav", 4, 2, "Class C (decal)", make_gov_grav),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se01_castle_dojo_warfare - Batch se01_b10 Magistrate Bugyosho & Roya Jail (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
