#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se04_b01.

World: sengoku_edo / Category: se04_ninja_port_festival / Batch: se04_b01
Title: 이가·고가 닌자 비밀 은신처·암기·기관 장치 (10)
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
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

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
# Helper motifs: 4-point steel shuriken & kunai dagger
# ---------------------------------------------------------------------------
def draw_shuriken_5x5(c: Canvas, cx: int, cy: int, lit: bool = True) -> None:
    stl = R["steel"]
    kur = R["kuro"]
    hi = stl[6] if lit else stl[5]
    mid = stl[4] if lit else stl[3]
    sh = stl[2]
    c.px(cx, cy - 2, hi)
    c.px(cx - 1, cy - 1, hi)
    c.px(cx, cy - 1, mid)
    c.px(cx - 2, cy, hi)
    c.px(cx - 1, cy, mid)
    c.px(cx, cy, kur[0])  # square central hole
    c.px(cx + 1, cy, mid)
    c.px(cx + 2, cy, sh)
    c.px(cx, cy + 1, mid)
    c.px(cx + 1, cy + 1, sh)
    c.px(cx, cy + 2, sh)


# ---------------------------------------------------------------------------
# 1. se-w04-nin-door (3x3 = 48x48, Class A)
# 회전하는 비밀 벽체(돈덴가에시) 목재 패널
# Subtly pivoted dark-cedar ninja hidden revolving wall panel with concealed finger groove.
# ---------------------------------------------------------------------------
def make_nin_door() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flr = R["floorwood"]
    crm = R["cream"]
    kin = R["kinari"]
    kur = R["kuro"]
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow beneath wall sill and forward-pivoted left panel edge
    c.rect(2, 43, 45, 45, asp[0])
    c.hline(10, 24, 46, asp[0])
    c.hline(4, 43, 46, asp[1])

    # --- 1) Fixed Outer Shinobi Mansion Wall Frame (x=2..45, y=3..43) ---
    # 3/4 Top Lintel Beam Thickness Plane (y=3..7, top-left lit aged cedar)
    c.rect(2, 3, 45, 8, dwd[0])
    c.px(2, 3, None)
    c.px(45, 3, None)
    c.hline(3, 44, 3, dwd[2])
    c.hline(3, 44, 4, ced[3])      # top-left sunlit lintel arris
    c.hline(3, 44, 5, wod[4])
    c.hline(3, 44, 6, wod[3])
    c.hline(3, 44, 7, dwd[3])      # front lintel arris
    c.hline(3, 44, 8, dwd[1])      # underside lintel shadow

    # Left & Right Fixed Wall Pillars + Shikkui Plaster / Wainscot Bays
    # Left wall bay (x=2..11, y=8..42)
    c.rect(2, 8, 11, 42, dwd[1])
    c.vline(2, 4, 42, dwd[0])
    c.vline(3, 8, 41, wod[4])      # sunlit left outer post edge
    c.vline(4, 8, 41, wod[2])
    # Upper shikkui plaster inset on left fixed wall (x=5..9, y=10..25)
    c.rect(5, 10, 9, 25, crm[3])
    c.hline(5, 9, 10, kin[1])
    c.vline(5, 10, 25, crm[4])
    c.vline(9, 10, 25, kin[2])
    # Lower dark-cedar wainscot planks on left bay (x=5..9, y=27..39)
    c.rect(5, 26, 9, 26, dwd[2])
    for lx in range(5, 10):
        col = wod[2] if lx % 2 == 0 else dwd[3]
        c.vline(lx, 27, 39, col)
    c.vline(10, 8, 41, dwd[2])
    c.vline(11, 8, 41, dwd[0])

    # Right wall bay (x=36..45, y=8..42)
    c.rect(36, 8, 45, 42, dwd[1])
    c.vline(36, 8, 41, dwd[0])
    c.vline(37, 8, 41, wod[2])
    # Upper shikkui plaster inset on right fixed wall (x=38..42, y=10..25)
    c.rect(38, 10, 42, 25, crm[2])
    c.hline(38, 42, 10, kin[0])
    c.vline(38, 10, 25, crm[3])
    c.vline(42, 10, 25, kin[1])
    # Lower dark-cedar wainscot planks on right bay (x=38..42, y=27..39)
    c.rect(38, 26, 42, 26, dwd[2])
    for rx in range(38, 43):
        col = dwd[3] if rx % 2 == 0 else dwd[2]
        c.vline(rx, 27, 39, col)
    c.vline(43, 8, 41, dwd[2])
    c.vline(44, 8, 41, dwd[1])
    c.vline(45, 4, 42, dwd[0])

    # --- 2) Bottom Threshold Sill (Shikii, y=40..43) with Pivot Socket & Scratch Arc ---
    c.rect(2, 40, 45, 43, dwd[0])
    c.hline(3, 44, 40, flr[3])     # 3/4 top surface of threshold sill
    c.hline(3, 44, 41, flr[2])
    c.hline(3, 44, 42, dwd[2])     # front vertical face of threshold
    c.hline(3, 44, 43, dwd[0])
    # Subtle brass/iron wear arc scratched onto threshold by revolving door
    for sx in range(13, 35):
        if sx % 2 == 0:
            c.px(sx, 41, ibu[4])

    # --- 3) Secret Passage Void Behind Revolving Panel ---
    # Left sliver (x=12..13) & Right recessed gap (x=32..35, y=9..39)
    c.rect(12, 9, 35, 39, ink[0])
    c.rect(32, 9, 35, 39, kur[0])
    # Glimpse of secret hidden corridor interior floorboards & concealed scroll/blade glint inside right gap!
    c.rect(32, 35, 35, 39, dwd[1])
    c.hline(32, 35, 36, wod[2])
    c.hline(32, 35, 38, dwd[2])
    # Faint steel kunai / brass lock mechanism gleaming inside the hidden passage shadow
    c.px(34, 21, ibu[4])
    c.px(34, 22, stl[5])
    c.px(33, 23, red[2])

    # --- 4) Central Revolving Wall Panel (Dondengaeshi, x=11..32) Caught Mid-Pivot ---
    # Left side (x=11..23) swings FORWARD out toward viewer (bottom edge steps from y=41 out to y=44 at x=12!)
    # Right side (x=24..32) swings BACKWARD into secret room (bottom edge steps up to y=38 at x=32!)
    # Central vertical steel pivot axle at x=23..24 (top socket y=7..8, bottom socket y=40..42)
    c.rect(22, 7, 25, 8, ibu[2])
    c.px(23, 7, stl[5])
    c.px(24, 8, ibu[4])
    c.rect(22, 40, 25, 42, ibu[2])
    c.px(23, 40, stl[5])
    c.px(24, 41, cha[5])

    # Exposed 3/4 Left Vertical Thickness Edge of Forward-Swung Panel (x=11..12, y=10..44)
    c.vline(11, 10, 44, dwd[0])
    c.vline(12, 10, 44, ced[4])    # crisp top-left sunlit door thickness edge!
    # Concealed iron spring-bolt latch set into the exposed door edge (x=12, y=24..26)
    c.px(12, 24, ibu[2])
    c.px(12, 25, stl[5])
    c.px(12, 26, ibu[3])

    # Paint slanted 3/4 revolving dark-cedar panel column by column (x=13..32)
    for x in range(13, 33):
        # Perspective slant: x=13 is forward-most (yt=10, yb=44); x=23 is pivot (yt=9, yb=40); x=32 is recessed (yt=8, yb=37)
        t = (x - 13) / 19.0
        yt = int(round(10 - 2.0 * t))
        yb = int(round(44 - 6.5 * t))

        # 3/4 visible top thickness bevel on the forward-jutting left half (x=13..23)
        if x <= 23:
            c.px(x, yt - 1, dwd[0])
            c.px(x, yt, ced[3] if x < 20 else wod[4])
        else:
            c.px(x, yt, dwd[0])

        # Vertical tongue-and-groove dark cedar planks (plank width ~3px)
        plank_idx = (x - 13) // 3
        is_groove = ((x - 13) % 3 == 2)
        # Forward left half catches stronger top-left light; receding right half falls into cool shadow
        if is_groove:
            base_c = dwd[1] if x <= 23 else dwd[0]
        elif x <= 19:
            base_c = wod[4] if plank_idx % 2 == 0 else wod[3]
        elif x <= 25:
            base_c = wod[3] if plank_idx % 2 == 0 else dwd[4]
        else:
            base_c = dwd[3] if plank_idx % 2 == 0 else dwd[2]

        for y in range(yt + 1, yb):
            col = base_c
            # Subtle wood grain knots & vertical streaks
            if not is_groove and (x * 5 + y) % 13 == 0 and yt + 4 < y < yb - 4:
                col = ced[3] if x <= 18 else (wod[2] if x <= 25 else dwd[1])
            c.px(x, y, col)

        # Three horizontal reinforcing batten rails across the revolving panel (upper, mid, lower)
        for frac in (0.14, 0.52, 0.88):
            ry = int(round(yt + (yb - yt) * frac))
            c.px(x, ry - 1, ced[3] if x <= 21 else wod[3])
            c.px(x, ry, dwd[3] if x <= 22 else dwd[2])
            c.px(x, ry + 1, dwd[1])
            # Forged iron nail studs along batten rails
            if (x - 14) % 4 == 0 and x < 31:
                c.px(x, ry, stl[4] if x <= 22 else ibu[3])

        # Crisp bottom edge of revolving panel
        c.px(x, yb, dwd[0])
        if x <= 22:
            c.px(x, yb - 1, wod[2])

    # Concealed recessed shinobi finger groove (hikite) on right half of panel (x=28..30, y=22..26)
    c.rect(28, 22, 30, 26, dwd[0])
    c.vline(28, 22, 26, ink[0])
    c.vline(30, 22, 26, wod[3])    # inner right rim of recessed groove catches light
    c.px(29, 24, ibu[3])           # hidden release trigger pin inside finger pocket

    return c


# ---------------------------------------------------------------------------
# 2. se-w04-nin-rack (3x2 = 48x32, Class A)
# 수리검·쿠나이·연막탄·마름쇠 암기 벽면 랙
# Shadowy wooden shinobi armory board displaying throwing stars, kunai knives, and caltrops.
# ---------------------------------------------------------------------------
def make_nin_rack() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    red = R["red"]
    nav = R["navy"]
    cha = R["cha"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow under armory stand feet
    c.rect(3, 28, 44, 29, asp[0])
    c.hline(5, 42, 30, asp[1])

    # --- 1) 3/4 Heavy Charred-Cedar Armory Display Frame & Upper Cap Beam (x=3..44, y=2..28) ---
    c.rect(3, 2, 44, 27, dwd[0])
    c.px(3, 2, None)
    c.px(44, 2, None)
    # 3/4 Top cornice cap plane (y=2..5, top-left lit)
    c.hline(4, 43, 2, dwd[2])
    c.hline(4, 43, 3, ced[3])
    c.hline(4, 43, 4, wod[3])
    c.hline(4, 43, 5, dwd[1])

    # Left & Right thick vertical side stiles with 3/4 thickness (x=3..5 and x=42..44)
    c.vline(4, 3, 28, wod[4])
    c.vline(5, 5, 28, dwd[3])
    c.vline(42, 5, 28, dwd[3])
    c.vline(43, 3, 28, dwd[2])
    # Sturdy carved bracket feet at bottom corners (y=27..29)
    c.rect(3, 27, 7, 29, dwd[1])
    c.px(4, 27, wod[3])
    c.rect(40, 27, 44, 29, dwd[1])
    c.px(41, 27, dwd[3])

    # Iron corner reinforcement kanagu plates
    for kx, ky in ((4, 3), (42, 3), (4, 20), (42, 20)):
        c.rect(kx, ky, kx + 1, ky + 1, ibu[3])
        c.px(kx, ky, stl[5])

    # --- 2) Recessed Shadowy Backing Board Divided into 3 Armory Bays (x=6..41, y=6..19) ---
    c.rect(6, 6, 41, 19, dwd[1])
    for by in range(6, 20):
        for bx in range(6, 42):
            if (by - 6) % 4 == 0:
                c.px(bx, by, dwd[0])
            elif (bx + by) % 7 == 0:
                c.px(bx, by, dwd[2])
    # Two vertical divider battens separating Shuriken bay | Kunai bay | Smoke-bomb bay
    for vx in (18, 32):
        c.vline(vx, 6, 19, dwd[3])
        c.vline(vx + 1, 6, 19, dwd[0])

    # Bay 1 (Left, x=7..17): Four gleaming forged-steel Hira-Shuriken throwing stars on pegs
    draw_shuriken_5x5(c, 10, 9, lit=True)
    draw_shuriken_5x5(c, 15, 10, lit=False)
    draw_shuriken_5x5(c, 10, 15, lit=True)
    # Row of 3 slim Bo-shuriken iron throwing spikes bundled with crimson cord at lower-right of Bay 1 (x=14..16, y=14..18)
    for sx in (14, 15, 16):
        c.vline(sx, 14, 18, stl[5] if sx == 14 else stl[3])
        c.px(sx, 16, red[3])

    # Bay 2 (Center, x=20..31): Four hung Kunai throwing knives (ring pommels at top, cord grips, diamond blades)
    for kx in (21, 24, 27, 30):
        # Iron ring pommel on peg (y=7..8)
        c.px(kx, 7, stl[5])
        c.px(kx, 8, kur[0])
        # Cord-wrapped handle (y=9..11, alternating crimson & dark navy)
        grip_c = red[3] if kx in (21, 27) else nav[3]
        c.px(kx, 9, grip_c)
        c.px(kx, 10, grip_c)
        c.px(kx, 11, ibu[4])
        # Leaf/diamond steel blade pointing down (y=12..17)
        c.px(kx - 1, 13, stl[5])
        c.px(kx, 12, stl[6])
        c.px(kx, 13, stl[4])
        c.px(kx + 1, 13, ibu[2])
        c.px(kx, 14, stl[5])
        c.px(kx, 15, stl[4])
        c.px(kx, 16, stl[3])
        c.px(kx, 17, stl[5])  # sharp tip glint

    # Bay 3 (Right, x=34..41): Hanging Metsubushi blinding-powder eggs & Torinoko paper smoke bombs
    # Braided hanging cord across y=7..8
    c.hline(34, 41, 7, cha[5])
    # Two black-lacquered metsubushi eggs with red wax plug seals (x=35..36, x=39..40 at y=8..11)
    for ex in (35, 39):
        c.rect(ex, 9, ex + 1, 11, kur[2])
        c.px(ex, 9, kur[5])
        c.px(ex, 8, red[4])       # red wax fuse cap
    # Two cylindrical washi-wrapped torinoko smoke-grenades below (y=13..17)
    for tx in (35, 39):
        c.rect(tx, 14, tx + 1, 17, crm[4])
        c.px(tx, 14, crm[6])
        c.hline(tx, tx + 1, 15, red[3])  # red warning band
        c.px(tx, 13, cha[7])             # braided fuse wick

    # --- 3) Projecting 3/4 Lower Tray Shelf Holding Iron Makibishi Caltrops (x=5..42, y=20..27) ---
    # Shelf projects forward in 3/4 view (y=20..24 top plane, y=25..27 front drawer apron)
    c.rect(5, 20, 42, 24, dwd[2])
    c.hline(5, 42, 20, wod[4])     # rear inner shelf lip
    c.hline(5, 42, 24, ced[3])     # sunlit front lip of 3/4 tray!
    # Compartment dividers on tray top
    c.vline(18, 20, 24, wod[3])
    c.vline(32, 20, 24, wod[3])

    # Scattered spiky iron Makibishi caltrops inside left & center tray compartments (x=7..30, y=21..23)
    for mx, my in ((8, 22), (12, 21), (15, 22), (21, 22), (25, 21), (29, 22)):
        c.px(mx, my, stl[5])
        c.px(mx - 1, my + 1, stl[3])
        c.px(mx + 1, my + 1, ibu[2])
        c.px(mx, my - 1, stl[6])

    # Coiled dark wire & iron climbing spikes in right tray compartment (x=34..40, y=21..23)
    c.rect(34, 21, 39, 23, ibu[2])
    c.hline(35, 38, 21, stl[4])
    c.px(35, 22, kur[0])
    c.px(38, 22, cha[6])

    # Front apron below shelf with two slim concealed ammo drawers (y=25..27)
    c.rect(6, 25, 41, 27, dwd[1])
    c.frame(7, 25, 22, 27, dwd[2])
    c.frame(25, 25, 40, 27, dwd[2])
    c.hline(13, 16, 26, ibu[5])    # iron drawer pull left
    c.hline(31, 34, 26, ibu[5])    # iron drawer pull right

    return c


# ---------------------------------------------------------------------------
# 3. se-w04-nin-gear (3x2 = 48x32, Class A)
# 갈고리 밧줄(카기나와)·수상 보행구 장비함
# Open dark-lacquered shinobi gear chest with iron grappling hook, coil rope, and dark cowl.
# ---------------------------------------------------------------------------
def make_nin_gear() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    strw = R["straw"]
    nav = R["navy"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow under open chest + leaning mizugumo water-spider floats
    c.rect(3, 27, 45, 29, asp[0])
    c.hline(5, 44, 30, asp[1])

    # --- 1) Propped-Open Hinged Urushi Chest Lid at Rear (x=4..33, y=2..10) ---
    c.rect(4, 2, 33, 10, kur[0])
    c.px(4, 2, None)
    c.px(33, 2, None)
    # 3/4 Top rim of open lid (y=2..3)
    c.hline(5, 32, 2, kur[4])
    c.vline(4, 3, 10, kur[3])
    c.vline(33, 3, 10, kur[1])
    # Recessed dark crimson-brown inner lining of open lid (x=6..31, y=4..9)
    c.rect(6, 4, 31, 9, dwd[2])
    c.frame(6, 4, 31, 9, kur[2])
    # Leather equipment strap & spare steel lockpicks pinned inside chest lid
    c.hline(8, 29, 6, dwd[4])
    for px_pick in (11, 13, 15, 23, 25):
        c.vline(px_pick, 5, 8, stl[5] if px_pick % 2 == 1 else stl[3])
    # Iron corner hinge straps linking lid to chest body
    c.rect(7, 9, 9, 10, ibu[4])
    c.rect(28, 9, 30, 10, ibu[4])

    # --- 2) Open 3/4 Dark-Lacquered Shinobi Gear Chest Body (x=3..34, y=10..28) ---
    c.rect(3, 10, 34, 28, kur[0])
    # 3/4 Left, Right & Rear Top Rim Thickness of Open Chest Box (y=10..19)
    c.hline(4, 33, 10, kur[3])
    c.vline(4, 10, 19, kur[4])     # sunlit left chest wall rim
    c.vline(33, 10, 19, kur[2])    # right chest wall rim
    # Interior deep compartment cavity (x=5..32, y=11..18)
    c.rect(5, 11, 32, 18, dwd[0])
    c.vline(19, 11, 18, dwd[2])    # wooden interior divider partition

    # Left Compartment Contents: Heavy Coiled Hemp Rope + Forged 4-Claw Kaginawa Grappling Hook!
    # Thick coiled rope loops nested inside x=6..18, y=12..18
    c.ellipse(12, 15, 5.5, 3.2, cha[4])
    c.ellipse(12, 15, 4.2, 2.3, cha[6])
    c.ellipse(12, 15, 2.5, 1.3, cha[3])
    for rx, ry, rc in (
        (8, 14, yel[4]), (9, 13, cha[7]), (11, 13, yel[4]), (13, 13, cha[6]),
        (15, 14, cha[5]), (9, 16, cha[6]), (11, 17, cha[7]), (14, 16, cha[5]),
    ):
        c.px(rx, ry, rc)

    # Right Compartment Contents: Folded Navy-Black Shinobi Zukin Cowl & Chainmail Kusari Mesh
    c.rect(20, 12, 31, 18, nav[1])
    c.hline(21, 29, 12, nav[3])    # sunlit cloth fold
    c.hline(21, 30, 14, nav[2])
    c.hline(22, 30, 15, nav[0])    # deep fold crease
    c.hline(21, 28, 16, nav[2])
    # Peeking corner of steel chainmail hood lining & red shinobi knot cord
    for mx in range(27, 32):
        for my in range(13, 17):
            if (mx + my) % 2 == 0:
                c.px(mx, my, stl[4])
    c.px(23, 15, red[3])
    c.px(24, 15, red[4])

    # --- 3) Front Vertical Urushi Chest Face & Iron Fittings (y=19..28) ---
    c.hline(4, 33, 19, kur[5])     # crisp sunlit front chest rim bevel!
    c.rect(4, 20, 33, 27, kur[1])
    # Forged black-iron corner straps & riveted bands
    for bx in (4, 5, 32, 33):
        c.vline(bx, 20, 27, ibu[2])
    c.px(5, 21, stl[4])
    c.px(5, 26, stl[4])
    c.px(32, 21, stl[4])
    c.px(32, 26, stl[4])
    # Central iron & brass shinobi lock escutcheon plate (x=17..20, y=21..24)
    c.rect(17, 21, 20, 24, ibu[3])
    c.px(17, 21, stl[5])
    c.px(18, 22, cha[7])           # brass keyhole ring
    c.px(19, 23, kur[0])

    # Trailing Rope & Menacing 4-Prong Iron Kaginawa Grappling Hook Draping Over Front-Left Rim!
    # Rope trailing over front rim at x=10..11, y=18..21
    c.px(10, 18, yel[4])
    c.px(10, 19, cha[7])
    c.px(10, 20, cha[6])
    c.px(11, 20, cha[4])
    # Iron kaginawa shaft & eye-ring hanging at x=9..13, y=21..27
    c.px(10, 21, stl[6])           # iron tie ring
    c.vline(10, 22, 26, stl[5])    # central forged iron shank
    c.vline(11, 22, 26, ibu[2])    # shank shadow
    # Four sharp curved grappling claws hooking outward (left, front-left, right, center-down)
    # Left claw
    c.px(8, 25, stl[4])
    c.px(7, 24, stl[6])
    c.px(7, 23, stl[5])
    c.px(9, 26, stl[4])
    # Right claw
    c.px(12, 25, stl[4])
    c.px(13, 24, stl[5])
    c.px(13, 23, ibu[4])
    # Center-front barbed claw
    c.px(10, 27, stl[6])
    c.px(9, 27, ibu[3])

    # --- 4) Pair of Wooden Mizugumo (Shinobi Water-Walking Ring Pontoons) Leaning on Right (x=35..45, y=11..28) ---
    # Rear pontoon peeking at x=37..45, y=11..23
    c.ellipse(41, 17, 4.0, 5.5, dwd[2])
    c.ellipse(41, 17, 2.2, 3.2, asp[0])
    # Front circular cedar pontoon leaning in crisp 3/4 oval perspective (cx=39.5, cy=20.5, rx=4.5, ry=6.8)
    c.ellipse(39.5, 20.5, 4.6, 6.8, dwd[0])
    c.ellipse(39.5, 20.5, 3.8, 5.8, ced[3])
    c.ellipse(40.0, 20.8, 3.4, 5.2, wod[3])
    # Hollow inner ring cutout
    c.ellipse(39.8, 20.8, 2.0, 3.3, dwd[0])
    c.ellipse(40.0, 21.0, 1.4, 2.5, asp[1])
    # Cross-lashed wooden struts & central leather foot-harness pad
    c.hline(36, 43, 20, ced[4])
    c.vline(39, 15, 26, wod[4])
    c.rect(38, 19, 41, 22, dwd[2])
    c.px(39, 20, strw[4])          # hemp tie cord knot
    c.px(40, 21, cha[6])

    return c


# ---------------------------------------------------------------------------
# 4. se-w04-nin-herb (3x2 = 48x32, Class A)
# 독초·연막 화약 조제 은신처 약연·약병 탁자
# Dim wooden alchemy bench lined with bamboo smoke-bomb tubes, mortar, and sealed vials.
# ---------------------------------------------------------------------------
def make_nin_herb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    mid = R["midori"]
    fol = R["foliage"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    red = R["red"]
    crm = R["cream"]
    cha = R["cha"]
    yel = R["yellow"]
    stn = R["stone"]
    asp = R["asphalt"]

    # Ground contact shadow under 4 workbench legs
    c.rect(3, 28, 44, 29, asp[0])
    c.hline(5, 42, 30, asp[1])

    # --- 1) Lower Stretcher Shelf & 4 Thick Timber Legs (y=19..29) ---
    # Lower shelf holding powder jars & charcoal basket (x=5..42, y=24..27)
    c.rect(5, 24, 42, 27, dwd[1])
    c.hline(5, 42, 24, wod[2])
    # Ceramic saltpeter/sulfur storage jars on lower shelf
    for jx, jc in ((9, stn[3]), (15, cha[4]), (29, kur[3]), (35, crm[3])):
        c.rect(jx, 22, jx + 3, 26, jc)
        c.hline(jx, jx + 3, 22, red[3])  # red cloth jar lid seal
        c.vline(jx + 3, 23, 26, dwd[0])

    # Four sturdy corner legs (front pair x=4..6, x=41..43; rear pair peeking)
    for lx0 in (4, 41):
        c.rect(lx0, 19, lx0 + 2, 29, dwd[0])
        c.vline(lx0, 19, 28, wod[3])
        c.vline(lx0 + 1, 19, 28, dwd[3])

    # --- 2) Broad 3/4 Dark-Cedar Alchemy Workbench Top & Apothecary Apron (x=2..45, y=6..22) ---
    c.rect(2, 6, 45, 19, dwd[0])
    c.px(2, 6, None)
    c.px(45, 6, None)
    # 3/4 Tabletop plane (x=3..44, y=7..18)
    c.rect(3, 7, 44, 18, dwd[3])
    c.hline(3, 44, 7, ced[3])      # top-left sunlit rear bevel
    c.vline(3, 7, 18, ced[3])      # sunlit left bevel
    # Horizontal timber plank seams & subtle gray gunpowder/sulfur smudge on center board
    for py in (10, 14):
        c.hline(4, 43, py, dwd[2])
        c.hline(4, 43, py + 1, wod[3])
    c.hline(3, 44, 18, ced[4])     # crisp sunlit front tabletop arris!
    # Subtle spilled flash-powder dust near mortar
    for sx, sy in ((18, 15), (20, 16), (25, 15), (26, 14)):
        c.px(sx, sy, stn[4])

    # Front apron with 3 small apothecary herb drawers (y=19..22)
    c.rect(4, 19, 43, 22, dwd[1])
    for dx0, dx1 in ((7, 17), (19, 28), (30, 40)):
        c.frame(dx0, 19, dx1, 21, dwd[3])
        mx = (dx0 + dx1) // 2
        c.px(mx - 1, 20, crm[4])   # tiny white herb label slip
        c.px(mx + 1, 20, cha[6])   # brass ring pull

    # --- 3) Left Tabletop: Iron Boat-Shaped Yagen (薬研) Herb Grinder & Wolfsbane Sprigs (x=5..16) ---
    # Dried purple aconite (torikabuto) & green toxic herb bundle (x=5..9, y=8..11)
    c.line(5, 10, 9, 8, fol[3])
    c.line(6, 11, 9, 9, fol[4])
    c.px(5, 9, pnk[3])
    c.px(6, 8, pnk[4])
    c.px(7, 9, pnk[2])
    # Boat-shaped cast-iron Yagen trough (x=6..15, y=12..16)
    c.hline(6, 15, 13, ibu[4])
    c.rect(7, 14, 14, 16, ibu[2])
    c.hline(8, 13, 14, kur[0])     # dark recessed grinding slot
    c.hline(7, 14, 16, kur[1])
    # Vertical iron grinding wheel disc + wooden cross-axle handles in center of yagen (x=9..12, y=10..15)
    c.ellipse(10.5, 12.5, 1.8, 2.4, stl[4])
    c.vline(10, 10, 14, stl[6])
    c.hline(8, 13, 12, cha[6])     # wooden two-handed roller axle

    # --- 4) Center Tabletop: Stone Mortar & Bamboo Smoke-Bomb Canisters (x=17..30) ---
    # Stone mortar & pestle (suribachi) with dark flash-powder mix (x=17..22, y=10..15)
    c.ellipse(19.5, 13.0, 2.8, 2.2, stn[2])
    c.ellipse(19.5, 12.2, 2.4, 1.5, stn[4])
    c.ellipse(19.5, 12.2, 1.5, 0.9, kur[2])   # dark gunpowder inside mortar
    c.line(19, 12, 22, 8, ced[5])             # angled wooden pestle

    # Three upright green-bamboo smoke-bomb tubes (hatsuburi) bound with red cord & fuse wicks (x=23..30, y=3..15)
    for bx, bh_top, lit_c in ((24, 5, mid[5]), (27, 4, mid[6]), (29, 7, mid[4])):
        c.rect(bx, bh_top, bx + 1, 14, lit_c)
        c.vline(bx + 1, bh_top, 14, mid[2])
        c.hline(bx, bx + 1, bh_top, cha[6])       # cut bamboo rim + paper plug
        c.hline(bx, bx + 1, bh_top + 4, red[3])   # crimson sealing cord band
        c.hline(bx, bx + 1, 12, mid[3])           # bamboo node ring
        # Glowing/braided fuse cord curling out the top!
        c.px(bx, bh_top - 1, yel[5])
        c.px(bx + 1, bh_top - 2, red[4])

    # Pair of round black paper smoke spheres in front of bamboo tubes (x=23..27, y=15..17)
    for sx in (23, 26):
        c.rect(sx, 15, sx + 1, 16, kur[2])
        c.px(sx, 15, kur[5])
        c.px(sx + 1, 14, red[4])

    # --- 5) Right Tabletop: Sealed Poison & Antidote Vials + Apothecary Rack (x=32..43) ---
    # Wooden vial rack holding 3 glass vials (blue/teal/crimson tinctures, x=32..40, y=5..12)
    c.rect(32, 8, 41, 12, dwd[1])
    c.hline(32, 41, 8, wod[4])
    for vx, vcol_hi, vcol_lo, cap_c in (
        (33, gls[5], gls[3], red[4]),
        (36, tel[5], tel[3], cha[6]),
        (39, pnk[4], red[2], crm[5]),
    ):
        c.px(vx, 5, cap_c)         # wax/cork stopper
        c.px(vx, 6, gls[6])        # glass neck glint
        c.vline(vx, 7, 11, vcol_hi)
        c.vline(vx + 1, 7, 11, vcol_lo)

    # Larger globular glass poison flask with crimson paper talisman seal in front-right (x=37..42, y=11..17)
    c.ellipse(39.5, 14.5, 2.3, 2.2, gls[2])
    c.ellipse(39.2, 14.5, 1.6, 1.5, tel[4])
    c.px(38, 13, gls[6])           # bright specular highlight
    c.rect(39, 11, 40, 12, gls[4])
    c.hline(39, 40, 10, red[3])    # red wax cork seal
    c.px(41, 13, crm[5])           # tiny paper warning tag

    return c


# ---------------------------------------------------------------------------
# 5. se-w04-nin-map (3x2 = 48x32, Class A)
# 성곽 침투 설계도·암호문 놓인 비밀 책상
# Low dark desk spread with a detailed castle-keep floorplan, brush, and cipher scroll.
# ---------------------------------------------------------------------------
def make_nin_map() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    crm = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    gls = R["glass"]
    nav = R["navy"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]
    grn = R["green"]
    blu = R["blue"]
    stl = R["steel"]
    ibu = R["ibushi"]
    asp = R["asphalt"]

    # Ground contact shadow beneath low fuzukue intelligence desk
    c.rect(3, 27, 44, 29, asp[0])
    c.hline(5, 42, 30, asp[1])

    # --- 1) Low Dark-Lacquer & Walnut Fuzukue Secret Desk (x=2..45, y=6..28) ---
    # Curved low desk legs (left x=3..6, right x=41..44, y=20..28) with brass shoe caps
    for lx0, lx1 in ((3, 6), (41, 44)):
        c.rect(lx0, 20, lx1, 28, kur[1])
        c.vline(lx0, 20, 27, kur[3])
        c.hline(lx0, lx1, 28, cha[5])  # tarnished brass foot trim
    # Open center kneehole shadow under desk apron (x=7..40, y=24..27)
    c.rect(7, 24, 40, 26, asp[0])

    # Front desk apron with 2 lockable secret cipher drawers (x=5..42, y=20..23)
    c.rect(5, 20, 42, 23, kur[1])
    c.frame(7, 20, 22, 22, kur[2])
    c.frame(25, 20, 40, 22, kur[2])
    c.px(14, 21, cha[6])
    c.px(15, 21, ibu[4])
    c.px(32, 21, cha[6])
    c.px(33, 21, ibu[4])

    # Broad 3/4 Dark-Wood & Urushi Desk Top Plane (x=2..45, y=6..19)
    c.rect(2, 6, 45, 19, kur[0])
    c.px(2, 6, None)
    c.px(45, 6, None)
    c.hline(3, 44, 6, kur[3])      # rear urushi border rail
    c.vline(3, 6, 18, kur[4])      # sunlit left urushi border rail
    c.vline(44, 6, 18, kur[2])
    c.rect(4, 7, 43, 18, dwd[2])   # dark walnut inlay field
    for wx in range(5, 43, 6):
        c.hline(wx, min(42, wx + 3), 7, dwd[3])
    c.hline(3, 44, 19, kur[5])     # crisp sunlit front urushi arris!
    # Tarnished brass corner kanagu fittings on desktop corners
    for cx0, cy0 in ((3, 6), (43, 6), (3, 18), (43, 18)):
        c.px(cx0, cy0, cha[6])

    # --- 2) Spread Castle-Keep Infiltration Floorplan Blueprint (x=6..28, y=7..18) ---
    # Washi parchment sheet with slightly curled corners & drop edge shadow
    c.hline(7, 29, 18, dwd[0])
    c.vline(29, 8, 18, dwd[0])
    c.rect(6, 7, 28, 17, crm[5])
    c.hline(6, 27, 7, whi[5])      # sunlit top paper edge
    c.vline(6, 7, 17, whi[5])      # sunlit left paper edge
    c.hline(7, 28, 17, kin[3])

    # Drawn Castle Moat (outer blue-gray water rectangle x=9..25, y=9..15)
    c.frame(9, 9, 25, 15, gls[4])
    # Drawn Inner Ishigaki Stone Wall & Honmaru Tenshu Keep Floorplan (x=12..22, y=10..14)
    c.frame(12, 10, 22, 14, ink[2])
    c.rect(15, 11, 19, 13, kin[3])
    c.frame(15, 11, 19, 13, ink[1])  # central tenshu keep square
    c.px(17, 12, red[3])             # crimson target mark inside tenshu!
    # Dotted crimson shinobi infiltration path breaching NW moat corner into tenshu!
    for rx, ry in ((8, 14), (9, 13), (11, 12), (13, 12), (15, 12)):
        c.px(rx, ry, red[4])

    # Gleaming steel Shuriken pinning down the top-left corner of the floorplan (x=7..9, y=8..10)
    c.px(8, 8, stl[6])
    c.px(7, 9, stl[5])
    c.px(8, 9, kur[0])
    c.px(9, 9, stl[4])
    c.px(8, 10, ibu[3])
    # Iron paperweight bar holding bottom-right corner of map (x=25..27, y=16)
    c.hline(25, 27, 16, ibu[4])
    c.px(25, 16, stl[6])

    # Goshiki-mai (5-color shinobi coded rice grains) arranged above right corner of map (x=24..28, y=8)
    for gx, gc in ((24, red[4]), (25, yel[5]), (26, blu[4]), (27, grn[4]), (28, whi[6])):
        c.px(gx, 8, gc)

    # --- 3) Half-Unrolled Shinobi Cipher Scroll (x=30..38, y=8..17) ---
    # Navy silk brocade scroll backing + Top/Bottom wooden roller dowels
    c.rect(30, 8, 37, 17, nav[1])
    # Left rolled cylinder of cipher scroll (x=30..31, y=7..17)
    c.vline(30, 8, 17, nav[3])
    c.vline(31, 8, 17, nav[0])
    c.px(30, 7, cha[7])            # top ivory/brass scroll roller tip
    c.px(30, 18, cha[6])           # bottom roller tip
    # Exposed parchment face with vertical shinobi-moji cipher columns (x=32..37, y=9..16)
    c.rect(32, 9, 36, 16, crm[4])
    for cy in range(10, 16):
        if cy % 2 == 0:
            c.px(33, cy, ink[1])
            c.px(35, cy, ink[2])
        else:
            c.px(33, cy, red[3] if cy == 11 else ink[2])
            c.px(35, cy, ink[1])
    # Red cinnabar clan seal stamp at bottom of cipher scroll
    c.px(32, 15, red[3])

    # --- 4) Black Suzuri Inkstone & Bamboo Calligraphy Brush on Right (x=39..43, y=8..17) ---
    # Rectangular carved black stone inkstone (x=39..42, y=8..13)
    c.rect(39, 8, 42, 13, kur[1])
    c.frame(39, 8, 42, 13, kur[3])
    c.rect(40, 9, 41, 11, ink[0])  # wet sumi ink well
    c.px(40, 9, kur[5])            # wet ink specular glint
    # Slanted bamboo brush resting below/beside inkstone (x=38..42, y=14..17)
    c.line(42, 14, 39, 16, cha[6])
    c.px(38, 17, whi[5])           # white goat-hair brush tip
    c.px(38, 16, ink[0])           # ink-dipped tip

    return c


# ---------------------------------------------------------------------------
# 6. se-w04-nin-targ (2x3 = 32x48, Class A)
# 수리검 꽂힌 짚단·나무 표적판
# Scarred timber throwing target pierced cleanly by gleaming steel shuriken and kunai.
# ---------------------------------------------------------------------------
def make_nin_targ() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    yel = R["yellow"]
    cha = R["cha"]
    red = R["red"]
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    asp = R["asphalt"]

    # Ground contact shadow beneath heavy H-frame target skids
    c.rect(3, 43, 28, 45, asp[0])
    c.hline(5, 26, 46, asp[1])

    # --- 1) 3/4 Heavy Timber Base Skids, Uprights & Diagonal Braces (y=33..45) ---
    # Left & Right 3/4 front-to-back wooden base skids (x=4..9 and x=22..27, y=38..44)
    for sx0 in (4, 22):
        c.rect(sx0, 38, sx0 + 4, 44, dwd[0])
        c.rect(sx0 + 1, 38, sx0 + 3, 41, ced[3])   # 3/4 top face of skid
        c.rect(sx0 + 1, 42, sx0 + 3, 43, wod[2])   # front end-grain face of skid
    # Horizontal cross-beam tying the two skids together (x=8..23, y=39..42)
    c.rect(8, 39, 23, 42, dwd[1])
    c.hline(8, 23, 39, wod[4])
    c.hline(8, 23, 40, wod[2])
    # Two thick vertical timber posts rising into target board (x=6..8, x=23..25, y=33..40)
    for px0 in (6, 23):
        c.rect(px0, 33, px0 + 2, 40, dwd[1])
        c.vline(px0, 33, 40, wod[3])
    # Diagonal mortise knee braces + a fallen stray steel shuriken stuck into base beam!
    c.line(9, 36, 12, 39, wod[3])
    c.line(22, 36, 19, 39, dwd[3])
    c.px(15, 38, stl[6])
    c.px(15, 39, stl[4])
    c.px(16, 39, ibu[2])

    # --- 2) Heavy Scarred Cedar Target Backboard (x=4..27, y=3..35) ---
    c.rect(4, 3, 27, 35, dwd[0])
    c.px(4, 3, None)
    c.px(27, 3, None)
    # 3/4 Top Plank Thickness Bevel (y=3..6, top-left lit)
    c.hline(5, 26, 3, dwd[2])
    c.hline(5, 26, 4, ced[4])
    c.hline(5, 26, 5, wod[4])
    c.hline(5, 26, 6, dwd[1])
    # Left 3/4 vertical side thickness edge (x=4..6)
    c.vline(5, 4, 34, ced[3])
    c.vline(6, 6, 34, wod[3])

    # Vertical scarred timber planks forming backboard face (x=7..26, y=7..34)
    for tx in range(7, 27):
        p_idx = (tx - 7) // 4
        is_seam = ((tx - 7) % 4 == 3)
        col = dwd[1] if is_seam else (wod[3] if p_idx % 2 == 0 else dwd[4])
        c.vline(tx, 7, 34, col)
    # Iron corner strap brackets & rivets
    for bx, by in ((5, 6), (25, 6), (5, 32), (25, 32)):
        c.rect(bx, by, bx + 1, by + 2, ibu[3])
        c.px(bx, by, stl[5])
    # Deep diagonal blade slash gouges across exposed corners of timber board
    c.line(7, 8, 10, 11, dwd[0])
    c.line(8, 8, 11, 11, ced[4])
    c.line(22, 30, 25, 33, dwd[0])

    # --- 3) Bound Thick Woven Makiwara Straw Target Pad with Concentric Bullseye (cx=16.5, cy=20.0) ---
    # Rope lashings tying straw pad to corner posts
    for rx0, ry0, rx1, ry1 in ((6, 11, 9, 13), (24, 11, 26, 13), (6, 29, 9, 27), (24, 29, 26, 27)):
        c.line(rx0, ry0, rx1, ry1, cha[6])

    # Cast shadow of thick straw pad onto bottom-right of wooden backboard
    c.ellipse(17.5, 21.0, 9.2, 10.8, dwd[0])
    # Thick 3/4 straw disc outline & rim thickness
    c.ellipse(16.5, 20.0, 9.2, 10.8, dwd[1])
    c.ellipse(16.2, 19.8, 8.5, 10.0, yel[3])

    # Fill woven straw texture + concentric painted sumi-ink & crimson bullseye rings!
    for y in range(10, 31):
        for x in range(8, 26):
            dx = (x - 16.3) / 8.3
            dy = (y - 19.8) / 9.8
            dist2 = dx * dx + dy * dy
            if dist2 > 1.0:
                continue
            r = dist2 ** 0.5
            lit = (dx + dy < -0.15)
            # Base woven rice-straw texture
            straw_c = yel[4] if (lit and (x + y) % 2 == 0) else (
                yel[3] if (x * 2 + y) % 3 != 0 else cha[5]
            )
            if dx + dy > 0.65:
                straw_c = yel[2] if (x + y) % 2 == 0 else strw[2]

            # Concentric target rings: outer sumi ring, mid crimson ring, center crimson bullseye
            if 0.66 <= r <= 0.79:
                col = ink[2] if lit else ink[1]
            elif 0.36 <= r <= 0.50:
                col = red[3] if lit else red[1]
            elif r <= 0.17:
                col = red[4] if lit else red[2]
            else:
                col = straw_c
            c.px(x, y, col)

    # --- 4) Gleaming Steel Shuriken & Kunai Pierced Deep into the Target! ---
    # (A) Dead-center Bullseye: 4-point steel Hira-Shuriken embedded at angle (cx=16, cy=19)
    c.px(17, 21, dwd[0])           # crisp cast shadow on straw
    c.px(18, 20, dwd[0])
    c.px(16, 17, stl[6])
    c.px(15, 18, stl[6])
    c.px(16, 18, stl[4])
    c.px(14, 19, stl[5])
    c.px(15, 19, stl[4])
    c.px(16, 19, kur[0])
    c.px(17, 19, stl[3])
    c.px(16, 20, stl[3])
    c.px(17, 20, ibu[3])

    # (B) Upper-Right Ring: Second gleaming steel Shuriken embedded (cx=20, cy=14)
    c.px(21, 16, dwd[0])
    c.px(20, 12, stl[6])
    c.px(19, 13, stl[5])
    c.px(20, 13, stl[4])
    c.px(21, 14, stl[3])
    c.px(20, 14, kur[0])
    c.px(19, 14, stl[5])
    c.px(20, 15, ibu[3])

    # (C) Lower-Left Inner Ring: Heavy Kunai Dagger buried tip-first at 3/4 angle!
    # Blade tip embedded at (14, 24), crimson cord handle & steel ring jutting toward top-left (9, 21)
    c.line(10, 24, 14, 25, dwd[0])  # cast shadow of jutting kunai onto straw pad
    c.px(14, 24, ibu[2])            # impact puncture hole
    c.px(13, 23, stl[5])            # exposed steel blade shoulder
    c.px(13, 24, stl[3])
    c.px(12, 23, stl[6])
    # Crimson-wrapped handle jutting out (x=10..11, y=22)
    c.px(11, 22, red[4])
    c.px(11, 23, red[2])
    c.px(10, 22, red[3])
    # Steel ring pommel at outer end (x=8..9, y=20..21)
    c.px(9, 21, stl[6])
    c.px(8, 21, stl[4])
    c.px(9, 20, stl[5])

    return c


# ---------------------------------------------------------------------------
# 7. se-w04-nin-hook (2x3 = 32x48, Class A)
# 천장 다락방 올라가는 접이식 줄사다리
# Compact wooden-rung rope ladder anchored beside a dark ceiling trapdoor hatch.
# ---------------------------------------------------------------------------
def make_nin_hook() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath bottom rope coil & iron grappling anchor
    c.rect(6, 43, 27, 45, asp[0])
    c.hline(8, 25, 46, asp[1])

    # --- 1) 3/4 Overhead Ceiling Rafter Frame & Open Attic Trapdoor Hatch (x=2..29, y=2..16) ---
    c.rect(2, 2, 29, 15, dwd[0])
    c.px(2, 2, None)
    c.px(29, 2, None)
    # 3/4 Outer ceiling joist bevel (top-left lit cedar beams framing attic hatch)
    c.hline(3, 28, 2, ced[3])
    c.hline(3, 28, 3, wod[3])
    c.vline(3, 2, 14, ced[3])
    c.vline(4, 3, 14, wod[2])
    c.vline(27, 3, 14, dwd[2])
    c.vline(28, 2, 14, dwd[1])

    # Pitch-dark hidden attic crawlspace void inside hatch (x=5..26, y=4..12)
    c.rect(5, 4, 26, 12, ink[0])
    c.rect(6, 5, 18, 11, kur[0])
    # Subtle glimpse of stashed shinobi scroll tube & bamboo spear shaft resting inside dark attic!
    c.hline(7, 14, 7, dwd[3])
    c.px(8, 9, red[3])
    c.hline(9, 12, 9, crm[3])

    # Slid-aside wooden trapdoor hatch lid resting half-retracted on right side of attic frame (x=17..26, y=3..11)
    c.rect(17, 3, 26, 11, dwd[2])
    c.hline(17, 26, 3, ced[4])     # sunlit top-left edge of pushed-back wooden hatch cover
    c.vline(17, 3, 11, ced[3])
    for hx in (19, 22, 25):
        c.vline(hx, 4, 10, wod[3])
    c.hline(17, 26, 11, dwd[0])

    # Front 3/4 Ceiling Hatch Beam Sill & Forged Iron Anchor Hooks (y=13..15)
    c.hline(3, 28, 13, ced[3])     # sunlit inner hatch sill arris
    c.hline(3, 28, 14, wod[2])
    c.hline(3, 28, 15, dwd[0])
    # Twin heavy forged-iron hook brackets bolted over hatch sill at x=8..10 and x=20..22
    for ax in (8, 20):
        c.rect(ax, 12, ax + 2, 15, ibu[2])
        c.vline(ax, 12, 15, stl[5])
        c.px(ax + 1, 13, stl[6])   # iron bolt rivet glint

    # --- 2) Hanging Collapsible Hemp-and-Hardwood Shinobi Rope Ladder (x=7..23, y=15..43) ---
    # Subtle depth shadow wire behind ropes
    c.vline(10, 16, 42, asp[1])
    c.vline(22, 16, 42, asp[1])

    # Twin braided hemp vertical side ropes (x=9 and x=21, y=15..42)
    for ry in range(15, 43):
        c_left = yel[4] if ry % 2 == 0 else cha[6]
        c_right = cha[6] if ry % 2 == 0 else cha[4]
        c.px(9, ry, c_left)
        c.px(21, ry, c_right)

    # Six cylindrical notched cedar/bamboo ladder rungs (y=17, 22, 27, 32, 37, 41)
    for rung_y in (17, 22, 27, 32, 37, 41):
        # 3/4 round wooden rung (2px tall: sunlit top half, shaded underside)
        c.hline(7, 23, rung_y, ced[4])
        c.hline(7, 23, rung_y + 1, wod[2])
        c.px(7, rung_y, ced[5])        # sunlit left end-grain cap
        c.px(23, rung_y + 1, dwd[1])   # shaded right end-grain cap
        # Crimson & dark hemp whipping knots lashing ropes around each rung at x=9 and x=21
        c.px(9, rung_y, red[3])
        c.px(9, rung_y + 1, cha[4])
        c.px(21, rung_y, red[2])
        c.px(21, rung_y + 1, dwd[2])

    # --- 3) Coiled Slack Rope Bundle & Spare Iron Folding Hook on Floor (x=16..27, y=40..45) ---
    c.ellipse(21.5, 43.0, 4.5, 2.2, cha[4])
    c.ellipse(21.5, 42.6, 3.3, 1.5, cha[6])
    c.px(19, 42, yel[4])
    c.px(21, 42, yel[4])
    # Spare 3-claw iron grappling hook resting atop floor coil (x=23..26, y=41..44)
    c.line(23, 43, 26, 41, stl[5])
    c.px(26, 42, stl[6])
    c.px(25, 40, stl[4])
    c.px(26, 43, ibu[3])

    return c


# ---------------------------------------------------------------------------
# 8. se-w04-nin-lamp (1x2 = 16x32, Class A)
# 빛 차단 덮개 달린 닌자용 강도 등불(간도)
# Directional hooded tin-and-wood ninja dark-lantern casting a focused narrow golden beam.
# ---------------------------------------------------------------------------
def make_nin_lamp() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath compact shinobi lantern pedestal + warm golden light spill!
    c.rect(2, 28, 13, 30, asp[0])
    # Narrow focused golden beam hitting floor in front-right (x=7..14, y=28..31)
    c.hline(8, 13, 29, cha[4])
    c.hline(9, 14, 30, org[3])
    c.hline(10, 13, 30, yel[4])
    c.hline(11, 14, 31, cha[5])

    # --- 1) Compact Dark-Cedar Shinobi Night-Stand Pedestal (x=2..13, y=18..29) ---
    c.rect(2, 18, 13, 29, dwd[0])
    # 3/4 Pedestal Tabletop (y=18..21) illuminated on front-right by the gando's beam!
    c.hline(3, 12, 18, wod[3])
    c.rect(3, 19, 12, 20, dwd[3])
    # Focused golden light cone sweeping across tabletop from lantern mouth (x=7..12, y=18..21)
    c.hline(7, 11, 18, org[4])
    c.hline(7, 12, 19, yel[4])
    c.hline(8, 12, 20, org[4])
    c.hline(3, 7, 21, ced[3])
    c.hline(8, 12, 21, yel[5])     # glowing front table edge where beam spills over!

    # Pedestal front drawer & open lower shelf with spare oil bottle (y=22..29)
    c.rect(3, 22, 12, 24, dwd[2])
    c.px(7, 23, cha[6])            # tiny brass drawer pull
    c.px(8, 23, cha[5])
    # Four corner legs & small ceramic oil flask underneath (y=25..29)
    c.vline(3, 22, 29, wod[3])
    c.vline(4, 25, 29, dwd[2])
    c.vline(11, 25, 29, dwd[2])
    c.vline(12, 22, 29, dwd[1])
    c.rect(5, 25, 10, 27, asp[0])  # recess under stand
    c.rect(6, 25, 8, 27, cha[5])   # tiny ceramic oil bottle on bottom shelf
    c.px(7, 25, red[3])            # red stopper

    # --- 2) Shinobi Gando (強盗提灯) Hooded Tin-and-Wood Dark-Lantern (x=2..13, y=3..18) ---
    # Rear/top curved wooden grip handle & gyroscopic iron yoke bracket (x=2..8, y=3..9)
    c.hline(4, 7, 3, ced[4])
    c.hline(3, 8, 4, wod[3])
    c.vline(2, 5, 10, ced[3])      # curved rear wooden handle
    c.vline(3, 5, 10, dwd[2])
    c.px(8, 5, stl[5])             # iron pivot yoke pin at top of hood

    # Hammered tin/ibushi-iron & copper-banded directional bell hood (x=3..12, y=6..18)
    c.rect(4, 6, 11, 18, kur[0])
    # 3/4 Top curved metal dome of hooded shell (y=6..8, cool top-left metallic sheen, zero light leakage!)
    c.hline(5, 10, 6, ibu[4])
    c.hline(4, 11, 7, stl[5])
    c.hline(4, 10, 8, ibu[3])
    # Left shielded metal cylinder back (x=3..6, y=8..17) + copper reinforcing hoops
    c.vline(3, 8, 16, ibu[3])
    c.vline(4, 8, 17, stl[4])
    c.vline(5, 8, 17, ibu[2])
    # Copper/brass reinforcing bands wrapping the dark-lantern shell
    c.hline(4, 7, 9, cha[6])
    c.hline(4, 7, 16, cha[5])

    # Hinged open metal shutter visor on right edge (x=11..13, y=9..15)
    c.vline(12, 9, 15, ibu[4])
    c.px(13, 10, stl[5])
    c.px(13, 14, ibu[3])

    # Focused Glowing Front-Right Circular Aperture (x=6..11, y=9..17) — Gyroscopic Candle Core!
    c.rect(7, 9, 11, 17, cha[4])   # brass inner reflector dish
    c.rect(7, 10, 11, 16, org[3])
    c.rect(8, 10, 11, 15, org[4])
    c.rect(8, 11, 10, 14, yel[5])
    c.px(9, 12, whi[6])            # white-hot candle flame core!
    c.px(9, 13, yel[5])
    c.px(9, 14, red[3])            # tiny candle wick & wax cup inside gimbal
    # Bottom wooden base ring of gando resting on table (x=4..11, y=17..18)
    c.hline(4, 11, 17, cha[5])
    c.hline(5, 10, 18, dwd[1])

    return c


# ---------------------------------------------------------------------------
# 9. se-w04-nin-suit (2x3 = 32x48, Class A)
# 검은 닌자 복장·복면 걸린 은신처 옷걸이
# Simple dark timber stand draped with navy-black shinobi garb and mesh armguards.
# ---------------------------------------------------------------------------
def make_nin_suit() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    nav = R["navy"]
    blu = R["blue"]
    stl = R["steel"]
    ibu = R["ibushi"]
    red = R["red"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow beneath iko timber stand base
    c.rect(4, 43, 27, 45, asp[0])
    c.hline(6, 25, 46, asp[1])

    # --- 1) 3/4 Dark Timber Stand Base, Upright Post & Placed Jika-Tabi Boots (y=36..45) ---
    # Left & Right 3/4 base feet (x=5..8 and x=23..26, y=39..44)
    for fx0 in (5, 23):
        c.rect(fx0, 39, fx0 + 3, 44, dwd[0])
        c.rect(fx0 + 1, 39, fx0 + 2, 41, ced[3])
        c.rect(fx0 + 1, 42, fx0 + 2, 43, wod[2])
    # Horizontal lower tray plank connecting the feet (x=7..24, y=40..42)
    c.rect(7, 40, 24, 42, dwd[1])
    c.hline(7, 24, 40, wod[3])
    # Central vertical timber stand post visible between trousers & base (x=15..16, y=35..41)
    c.vline(15, 35, 41, wod[3])
    c.vline(16, 35, 41, dwd[1])

    # Pair of dark navy split-toe Jika-Tabi shinobi boots resting neatly on left of base tray (x=9..14, y=39..43)
    for bx in (9, 12):
        c.rect(bx, 39, bx + 1, 42, nav[1])
        c.px(bx, 39, nav[3])       # ankle cuff highlight
        c.px(bx, 42, kur[3])       # split-toe front highlight
        c.px(bx + 1, 42, kur[1])
    # Rolled shin-guards (kyahan) tied with crimson cord on right of base tray (x=18..22, y=39..42)
    c.rect(18, 39, 22, 41, kur[2])
    c.hline(18, 21, 39, kur[4])
    c.px(20, 40, red[3])

    # --- 2) Upper Timber T-Bar Hanger & Hooded Shinobi Zukin Cowl + Iron Menpo Mask (y=2..12) ---
    # Exposed ends of dark-cedar horizontal T-bar hanger (x=3..28, y=10..12) with upward finial tips
    c.rect(3, 10, 28, 12, dwd[0])
    c.hline(4, 27, 10, ced[3])
    c.hline(4, 27, 11, wod[2])
    c.px(3, 9, cha[6])             # brass left finial cap
    c.px(28, 9, cha[5])            # brass right finial cap

    # Top central post finial supporting the Shinobi-Zukin hood & armored brow/face mask (x=11..20, y=2..11)
    c.ellipse(15.5, 6.5, 4.2, 4.5, kur[0])
    c.ellipse(15.3, 6.3, 3.4, 3.8, nav[1])
    # Top-left sunlit indigo-black cowl folds
    c.hline(13, 16, 3, nav[3])
    c.hline(12, 17, 4, nav[2])
    c.vline(12, 4, 8, nav[3])
    # Forged dark-steel forehead plate (hitai-ate) & shadowed eye-slit with iron half-mask (y=5..9)
    c.hline(13, 18, 5, stl[5])     # gleaming steel hitai-ate brow guard!
    c.px(13, 5, stl[6])
    c.hline(13, 18, 6, kur[0])     # mysterious dark eye slit
    c.px(14, 6, ibu[5])            # subtle glint inside eye slit
    c.px(17, 6, ibu[4])
    # Lower wrapped cloth & dark iron menpo face-guard (y=7..10)
    c.rect(13, 7, 18, 9, kur[2])
    c.hline(13, 17, 7, nav[2])
    c.hline(14, 17, 10, nav[0])

    # --- 3) Draped Navy-Black Shinobi Shozoku Garb, Kusari Chainmail & Tekko Armguards (y=10..37) ---
    # Outstretched sleeves draped over T-bar (x=4..9 left sleeve, x=22..27 right sleeve, y=11..23)
    # Left sleeve + steel-mesh Tekko armguard
    c.rect(4, 11, 9, 22, kur[0])
    c.rect(5, 11, 9, 17, nav[2])
    c.vline(5, 11, 17, nav[3])     # sunlit left shoulder/sleeve edge
    # Armored steel-mesh tekko gauntlet hanging from left cuff (x=5..8, y=18..22)
    c.rect(5, 18, 8, 22, ibu[2])
    for ty in range(18, 22):
        for tx in range(5, 9):
            if (tx + ty) % 2 == 0:
                c.px(tx, ty, stl[5] if tx <= 6 else stl[3])
    c.hline(5, 8, 18, red[3])      # crimson wrist binding cord

    # Right sleeve + steel-mesh Tekko armguard
    c.rect(22, 11, 27, 22, kur[0])
    c.rect(22, 11, 26, 17, nav[1])
    c.vline(22, 12, 17, nav[2])
    c.rect(23, 18, 26, 22, ibu[1])
    for ty in range(18, 22):
        for tx in range(23, 27):
            if (tx + ty) % 2 == 0:
                c.px(tx, ty, stl[4] if tx <= 24 else ibu[3])
    c.hline(23, 26, 18, red[2])

    # Main Torso Uwagi Stealth Jacket (x=9..22, y=10..26)
    c.rect(9, 10, 22, 26, kur[0])
    c.rect(10, 11, 21, 25, nav[1])
    c.vline(10, 11, 24, nav[3])    # sunlit left torso fold
    c.vline(11, 11, 24, nav[2])
    # V-neck overlapped kimono collar revealing gleaming steel Kusari-katabira chainmail vest underneath!
    for cy_m in range(11, 17):
        half_w = max(0, (17 - cy_m) // 2)
        for cx_m in range(15 - half_w, 17 + half_w):
            c.px(cx_m, cy_m, stl[5] if (cx_m + cy_m) % 2 == 0 else ibu[2])
    # Crisp overlapped navy-white/indigo collar lapels framing the chainmail V
    c.line(12, 11, 16, 18, nav[4])
    c.line(19, 11, 15, 17, blu[2])
    # Diagonal stealth chest utility loops / kunai pocket seam on left breast
    c.hline(11, 13, 16, kur[4])
    c.px(12, 15, stl[5])           # tucked steel bo-shuriken tip peeking from chest loop!

    # Tied Waist Sash (Obi, x=10..21, y=24..26) + Tucked Tantō / Shinobi-Gatana Hilt!
    c.rect(10, 24, 21, 26, kur[2])
    c.hline(10, 20, 24, kur[4])
    c.rect(14, 24, 17, 26, nav[3])  # central knot
    c.px(15, 25, red[3])            # hidden crimson cord core in knot
    # Diagonal black-lacquered tanto hilt & guard tucked into obi (x=11..18, y=22..27)
    c.line(12, 22, 14, 24, red[3])  # red-cord wrapped tanto tsuka hilt
    c.px(11, 21, stl[5])            # steel kashira pommel cap
    c.px(14, 23, cha[7])            # square brass tsuba handguard

    # Lower Divided Shinobi Hakama Trousers hanging down (x=10..21, y=27..37)
    # Left hakama leg (x=10..15) & Right hakama leg (x=16..21) with crisp vertical pleats
    c.rect(10, 27, 14, 37, nav[1])
    c.rect(17, 27, 21, 37, kur[1])
    c.vline(10, 27, 36, kur[0])
    c.vline(11, 27, 36, nav[3])    # sunlit pleat highlight
    c.vline(13, 28, 36, nav[2])
    c.vline(15, 27, 35, kur[0])    # center trouser split
    c.vline(16, 27, 35, kur[0])
    c.vline(18, 28, 36, nav[2])
    c.vline(20, 28, 36, nav[1])
    c.vline(21, 27, 36, kur[0])
    c.hline(10, 14, 37, kur[0])
    c.hline(17, 21, 37, kur[0])

    return c


# ---------------------------------------------------------------------------
# 10. se-w04-nin-trap (3x2 = 48x32, Class C, decal=true)
# 바닥 비밀 함정문·휘파람 마루(우구이스바리)(바닥)
# Walkable dark wood floorboards featuring a recessed concealed ninja floor hatch seam.
# ---------------------------------------------------------------------------
def make_nin_trap() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flr = R["floorwood"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    cha = R["cha"]

    # Class C flat walkable floor decal: NO external drop shadow, calm low-contrast dark woodgrain!
    # Framed cleanly inside x=1..46, y=1..30 as an authentic shinobi mansion Uguisubari corridor section.
    c.rect(1, 1, 46, 30, dwd[1])

    # Horizontal Uguisubari (nightingale singing floor) dark-cedar plank courses (5px tall each: y=2..6, 7..11, 12..16, 17..21, 22..26, 27..29)
    plank_rows = [
        (2, 6, 18, 0),
        (7, 11, 33, 1),
        (12, 16, 11, 0),
        (17, 21, 37, 1),
        (22, 26, 23, 0),
        (27, 29, 31, 1),
    ]
    for y0, y1, joint_x, tone_shift in plank_rows:
        for y in range(y0, y1 + 1):
            for x in range(2, 46):
                if y == y1 and y1 < 29:
                    # Calm horizontal plank groove seam
                    col = dwd[1]
                elif x == joint_x and not (14 <= x <= 33 and 7 <= y <= 24):
                    # Staggered vertical plank butt-joint outside the central trapdoor
                    col = dwd[1]
                else:
                    # Subtle low-contrast aged cedar woodgrain
                    is_right = (x > joint_x)
                    base = dwd[3] if ((tone_shift + int(is_right)) % 2 == 0) else wod[2]
                    if y == y0:
                        col = wod[3] if (x + y0) % 5 != 0 else base
                    elif (x * 3 + y * 5) % 13 == 0:
                        col = flr[1]
                    elif (x + y * 2) % 9 == 0:
                        col = dwd[2]
                    else:
                        col = base
                c.px(x, y, col)

        # Tiny flush iron Uguisubari nightingale clamp nail-heads beside plank butt-joints!
        if not (14 <= joint_x <= 33 and 7 <= y0 <= 22) and y1 - y0 >= 3:
            c.px(joint_x - 1, y0 + 1, ibu[3])
            c.px(joint_x + 1, y0 + 2, ibu[3])

    # Outer 1px mortised floor-border trim (x=1..46, y=1..30)
    c.hline(1, 46, 1, wod[2])
    c.vline(1, 1, 30, wod[2])
    c.hline(1, 46, 30, dwd[1])
    c.vline(46, 1, 30, dwd[1])

    # --- Recessed Concealed Shinobi Floor Trapdoor Hatch (Agebuta / Otoshiana Seam, x=14..33, y=7..24) ---
    # 1px recessed perimeter shadow seam revealing hidden square floor hatch cut across the planks!
    c.hline(14, 33, 7, kur[0])     # top recessed hatch cut
    c.vline(14, 7, 24, kur[0])     # left recessed hatch cut
    c.hline(14, 33, 24, kur[0])    # bottom recessed hatch cut
    c.vline(33, 7, 24, kur[0])     # right recessed hatch cut (slightly wider 1px dark crawlspace crack)

    # Subtle 1-step top-left bevel along inside & outside edges of the sunken hatch so it reads crisply without harsh contrast
    c.hline(15, 32, 8, wod[3])     # sunlit top edge of sunken hatch lid
    c.vline(15, 8, 23, wod[3])     # sunlit left edge of sunken hatch lid
    c.hline(15, 32, 23, dwd[1])    # shaded bottom inner edge
    c.vline(32, 8, 23, dwd[1])     # shaded right inner edge
    c.hline(14, 33, 25, ced[2])    # floor rim catching light just below bottom hatch seam
    c.vline(34, 7, 24, wod[3])     # floor rim catching light just right of right hatch seam

    # Two flush blackened-iron mortise hinges along the top hatch seam (x=18..20 and x=27..29, y=6..8)
    for hx in (18, 27):
        c.rect(hx, 6, hx + 2, 8, ibu[1])
        c.px(hx, 7, ibu[4])
        c.px(hx + 2, 7, ibu[3])

    # Recessed flush iron ring-pull / hidden latch pocket on the left side of hatch (x=16..18, y=15..17)
    c.rect(16, 15, 18, 17, dwd[0])
    c.px(17, 15, ibu[4])           # sunken iron pull ring top
    c.px(17, 16, stl[4])           # subtle metallic ring glint
    c.px(18, 16, cha[4])           # brass pivot pin

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w04-nin-door", 3, 3, "Class A", make_nin_door),
    ("se-w04-nin-rack", 3, 2, "Class A", make_nin_rack),
    ("se-w04-nin-gear", 3, 2, "Class A", make_nin_gear),
    ("se-w04-nin-herb", 3, 2, "Class A", make_nin_herb),
    ("se-w04-nin-map", 3, 2, "Class A", make_nin_map),
    ("se-w04-nin-targ", 2, 3, "Class A", make_nin_targ),
    ("se-w04-nin-hook", 2, 3, "Class A", make_nin_hook),
    ("se-w04-nin-lamp", 1, 2, "Class A", make_nin_lamp),
    ("se-w04-nin-suit", 2, 3, "Class A", make_nin_suit),
    ("se-w04-nin-trap", 3, 2, "Class C (decal)", make_nin_trap),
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
        "Sengoku/Edo se04_ninja_port_festival - Batch se04_b01 Iga/Koga Ninja Hideout & Gadgets (4x QA + 1x | sengoku-edo.json)",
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

        short_id = item_id.replace("se-w04-", "")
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
