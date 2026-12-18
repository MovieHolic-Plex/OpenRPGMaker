#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF03 batch sf03_b03.

Slug: sf03_orbital_plaza_industry / Batch: sf03_b03
Title: 정제소·광물 가공 공장·컨베이어 라인 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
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

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w03-ind-smelt (3x3 = 48x48, Class A)
# Armored industrial ore smelter glowing bright orange-amber inside its
# reinforced furnace slit.
# ---------------------------------------------------------------------------
def make_ind_smelt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    org = R["orange"]
    aka = R["aka"]
    mpl = R["maple"]
    whi = R["white"]
    gls = R["glass"]
    grn = R["green"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.ellipse(25.0, 44.0, 20.5, 2.8, asp[0])
    c.rect(6, 43, 44, 45, asp[0])
    c.hline(8, 43, 46, asp[1])

    # Left & Right external coolant manifold pipes hugging side flanks
    c.rect(1, 21, 3, 39, kur[0])
    c.vline(2, 22, 38, stl[4])
    c.hline(1, 3, 25, org[3])
    c.hline(1, 3, 34, org[3])

    c.rect(44, 21, 46, 39, kur[0])
    c.vline(45, 22, 38, stl[2])
    c.hline(44, 46, 25, org[2])
    c.hline(44, 46, 34, org[2])

    # Main chamfered octagonal armored smelter hull (x=3..44, y=6..44)
    c.rect(5, 6, 42, 44, kur[0])
    c.rect(3, 9, 44, 42, kur[0])
    c.rect(4, 7, 43, 43, kur[0])

    # --- 1) 3/4 Armored Top Deck (y=6..18 -> 13px deep visible top plane!) ---
    c.rect(6, 7, 41, 17, stl[3])
    c.rect(4, 9, 43, 16, stl[3])
    c.rect(5, 8, 42, 17, ibu[4])
    # Top-left sunlit armor bevel & recessed thermal deck plates
    c.hline(6, 41, 7, ibu[5])
    c.vline(4, 9, 16, ibu[5])
    c.vline(43, 9, 16, stl[2])
    c.rect(7, 9, 40, 15, stl[3])
    # Recessed heat-radiator grill channels on left & right of top deck
    for gx in (9, 11, 13, 34, 36, 38):
        c.vline(gx, 10, 14, kur[1])
        c.px(gx, 12, org[3])  # faint internal furnace heat glow through top vents

    # Twin Rear Armored Exhaust Stacks rising from rear-top (y=1..10)
    for sx0, sx1 in ((7, 16), (31, 40)):
        c.rect(sx0, 2, sx1, 10, kur[0])
        c.rect(sx0 + 1, 1, sx1 - 1, 9, kur[0])
        # Stack cylinder wall
        c.rect(sx0 + 1, 4, sx1 - 1, 9, stl[3])
        c.vline(sx0 + 1, 4, 9, ibu[5])
        c.vline(sx0 + 2, 4, 9, ibu[6])
        c.vline(sx1 - 1, 4, 9, stl[1])
        # 3/4 elliptical stack rim + glowing hot ember flue interior
        c.rect(sx0 + 1, 2, sx1 - 1, 4, ibu[5])
        c.hline(sx0 + 2, sx1 - 2, 4, ibu[6])
        c.rect(sx0 + 2, 2, sx1 - 2, 3, mpl[1])
        c.hline(sx0 + 3, sx1 - 3, 3, org[3])
        c.px(sx0 + 4, 2, org[4])
        # Bolted collar flange at stack base
        c.hline(sx0, sx1, 9, stl[4])
        c.hline(sx0 + 1, sx1 - 1, 10, kur[0])

    # Central Top Plasma Magnetic Injector Dome (x=18..29, y=8..15)
    c.ellipse(23.5, 11.5, 5.5, 3.6, kur[0])
    c.ellipse(23.5, 11.2, 4.6, 2.8, ibu[4])
    c.ellipse(23.2, 10.8, 3.4, 2.0, ibu[6])
    # Cyan plasma containment ring on dome collar
    for cx_p, cy_p in [(19, 12), (20, 13), (22, 14), (25, 14), (27, 13), (28, 12)]:
        c.px(cx_p, cy_p, gls[5])
    c.px(23, 10, whi[6])

    # Crisp 3/4 front top armor cornice & overhang shadow (y=17..19)
    c.hline(5, 42, 17, ibu[6])
    c.hline(6, 28, 17, whi[5])  # strong top-left daylight catch
    c.hline(4, 43, 18, stl[2])
    c.hline(4, 43, 19, kur[0])

    # --- 2) Front Elevation: Armored Buttresses + Blazing Plasma Slit (y=20..44) ---
    # Left Heavy Buttress Pier (x=4..11, y=20..43)
    c.rect(4, 20, 11, 43, stl[3])
    c.vline(4, 20, 42, ibu[5])
    c.vline(5, 20, 42, stl[4])
    c.vline(11, 20, 43, kur[1])
    # Right Heavy Buttress Pier (x=36..43, y=20..43)
    c.rect(36, 20, 43, 43, stl[2])
    c.vline(36, 20, 43, stl[4])
    c.vline(43, 20, 42, kur[1])

    # Diagonal hazard amber-and-slate warning chevrons on left & right piers (y=21..25)
    for py in range(21, 26):
        for px_l in range(5, 11):
            c.px(px_l, py, org[4] if (px_l + py) % 3 != 0 else kur[1])
        for px_r in range(37, 43):
            c.px(px_r, py, org[3] if (px_r + py) % 3 != 0 else kur[1])
    # Rivet bolts & telemetry box on right pier
    for ry in (28, 33, 38):
        c.px(6, ry, ibu[6])
        c.px(9, ry, kur[1])
        c.px(41, ry, stl[4])
    c.rect(37, 28, 41, 33, kur[1])
    c.rect(38, 29, 40, 31, gls[2])
    c.px(38, 30, gls[5])
    c.px(39, 30, grn[4])
    c.px(38, 32, org[4])

    # Central Furnace Blast Face (x=12..35, y=20..43)
    c.rect(12, 20, 35, 43, kur[2])
    c.hline(12, 35, 20, stl[4])
    # Heavy heat-shield brow visor over furnace slit (x=12..35, y=21..23)
    c.rect(12, 21, 35, 23, stl[3])
    c.hline(13, 34, 22, ibu[5])
    c.hline(12, 35, 23, kur[0])

    # Reinforced Furnace Viewing Slit (x=13..34, y=24..31) — Blazing Orange-Amber Plasma!
    c.rect(13, 24, 34, 31, mpl[1])
    c.rect(14, 24, 33, 30, mpl[3])
    c.rect(15, 25, 32, 29, org[3])
    c.rect(16, 25, 31, 28, org[4])
    c.hline(17, 30, 26, org[5])
    c.hline(18, 29, 27, org[5])
    # Incandescent white-hot plasma arc core & dark floating ore chunks inside slit
    c.hline(20, 27, 26, whi[6])
    c.px(19, 27, whi[6])
    c.px(25, 27, whi[6])
    # Chunk silhouettes in molten bath + vertical armored Mullion bars
    c.rect(17, 28, 19, 29, mpl[2])
    c.rect(27, 28, 29, 29, org[2])
    for mx in (19, 28):
        c.vline(mx, 24, 30, kur[1])
        c.px(mx, 26, org[3])  # intense glare bleeding across bar
    # Warm orange upward/downward light spill onto lower sill!
    c.hline(13, 34, 31, aka[5])
    c.hline(15, 32, 31, org[4])
    c.hline(13, 34, 32, aka[3])

    # Lower Armored Crucible Hearth & Slag Tap Spout (x=14..33, y=33..44)
    c.rect(14, 33, 33, 43, stl[2])
    c.frame(14, 33, 33, 43, kur[1])
    # Ribbed blast door clamps
    for cx_b in (16, 20, 27, 31):
        c.vline(cx_b, 34, 41, stl[4])
        c.vline(cx_b + 1, 34, 41, kur[1])
    # Central glowing molten slag tap spout & crucible basin (x=21..26, y=35..44)
    c.rect(21, 35, 26, 44, kur[0])
    c.rect(22, 36, 25, 43, stl[2])
    c.vline(23, 36, 41, org[4])
    c.vline(24, 37, 41, org[3])
    c.px(23, 37, org[5])
    c.hline(22, 25, 42, org[4])  # glowing hot crucible pool at foot
    c.hline(22, 25, 43, aka[3])

    # Bolted steel anchor feet at base corners
    c.rect(4, 42, 10, 44, kur[0])
    c.hline(5, 9, 43, stl[4])
    c.rect(37, 42, 43, 44, kur[0])
    c.hline(38, 42, 43, stl[3])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w03-ind-conv (4x2 = 64x32, Class A)
# Heavy steel industrial conveyor carrying glowing raw crystal ore chunks.
# ---------------------------------------------------------------------------
def make_ind_conv() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    org = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    grn = R["green"]
    whi = R["white"]
    stn = R["stone"]
    asp = R["asphalt"]

    # Ground contact shadow pads under 3 support stanchions + belt overhang shade
    c.rect(3, 28, 61, 29, asp[1])
    for lx0, lx1 in ((4, 12), (28, 36), (51, 59)):
        c.rect(lx0, 27, lx1 + 1, 30, asp[0])

    # --- 3 Heavy H-Beam Stanchion Legs (open space between legs!) ---
    for lx0 in (5, 29, 52):
        c.rect(lx0, 21, lx0 + 5, 29, kur[0])
        c.rect(lx0 + 1, 21, lx0 + 4, 28, stl[3])
        c.vline(lx0 + 1, 21, 28, ibu[5])
        c.vline(lx0 + 3, 22, 27, kur[1])  # H-beam web recess
        # Flanged floor footplate
        c.rect(lx0 - 1, 27, lx0 + 6, 29, kur[0])
        c.hline(lx0, lx0 + 5, 28, stl[4])
        c.px(lx0, 28, ibu[6])
        c.px(lx0 + 5, 28, stl[2])

    # Underslung Electric Drive Motor & Gearbox Housing (x=13..22, y=21..26)
    c.rect(13, 21, 22, 26, kur[0])
    c.rect(14, 22, 21, 25, stl[2])
    for fx in (15, 17, 19):
        c.vline(fx, 22, 25, stl[4])  # motor cooling fins
    c.px(21, 23, org[4])  # drive torque indicator LED

    # --- Conveyor Main Bed & Side Rails (x=1..62, y=7..21) ---
    # Curved end-roller drums at x=1..4 and x=59..62
    c.rect(1, 9, 4, 20, kur[0])
    c.rect(2, 10, 4, 19, stl[4])
    c.vline(2, 11, 18, ibu[6])

    c.rect(59, 9, 62, 20, kur[0])
    c.rect(59, 10, 61, 19, stl[2])
    c.vline(60, 11, 18, stl[4])

    # Main conveyor frame box (x=3..60, y=7..21)
    c.rect(3, 7, 60, 21, kur[0])

    # Rear raised steel guide rail (y=7..9 -> 3/4 top edge)
    c.hline(4, 59, 7, stl[1])
    c.hline(4, 59, 8, ibu[5])
    c.hline(4, 59, 9, stl[2])

    # 3/4 Segmented Roller Belt Top Surface (x=3..60, y=10..15 -> 6px deep belt plane)
    c.rect(3, 10, 60, 15, kur[1])
    for rx in range(4, 59, 3):
        # Individual heavy steel/rubber conveyor rollers
        c.vline(rx, 10, 15, stl[3])
        c.vline(rx + 1, 10, 15, stl[2])
        c.px(rx, 11, ibu[5])  # top-left metallic roller sheen
        c.px(rx, 12, stl[4])

    # --- 3 Raw Glowing Space-Mineral Crystal Ore Chunks on the Belt! ---
    # Chunk 1 (Left, x=8..17, y=5..14): Dark asteroid rock bursting with cyan-sapphire crystals
    c.ellipse(12.5, 11.5, 4.8, 2.8, kur[0])
    c.rect(9, 9, 16, 13, stn[1])
    c.rect(10, 8, 15, 12, stn[2])
    c.px(9, 10, stn[4])
    # Jagged glowing cyan crystal prisms jutting upward-left & upward-right
    for ox, oy, oc in [
        (11, 5, whi[6]), (11, 6, gls[6]), (12, 6, gls[5]), (10, 7, gls[6]),
        (11, 7, gls[5]), (12, 7, gls[4]), (13, 6, gls[6]), (14, 7, gls[5]),
        (14, 8, gls[3]), (11, 8, gls[5]), (12, 8, blu[4]), (13, 9, gls[5]),
        (10, 9, gls[4]), (15, 9, blu[3]), (12, 10, gls[6]),
    ]:
        c.px(ox, oy, oc)

    # Chunk 2 (Center-left, x=23..33, y=4..14): Heavy iron-ore boulder with glowing amber-plasma crystal core
    c.ellipse(28.0, 11.5, 5.2, 2.8, kur[0])
    c.rect(24, 8, 32, 13, kur[2])
    c.rect(25, 7, 31, 12, stl[2])
    c.px(25, 8, stl[4])
    for ox, oy, oc in [
        (27, 4, whi[6]), (27, 5, org[5]), (28, 5, org[4]), (26, 6, org[5]),
        (27, 6, org[4]), (28, 6, org[3]), (29, 6, org[5]), (30, 7, org[4]),
        (26, 7, org[4]), (27, 7, whi[6]), (28, 7, org[4]), (29, 8, org[3]),
        (26, 9, org[5]), (28, 9, org[4]), (30, 9, org[2]), (27, 10, org[3]),
    ]:
        c.px(ox, oy, oc)

    # Chunk 3 (Right, x=47..56, y=5..14): Faceted emerald-teal xenocrystal cluster
    c.ellipse(51.5, 11.5, 4.6, 2.7, kur[0])
    c.rect(48, 9, 55, 13, stn[1])
    for ox, oy, oc in [
        (51, 5, whi[6]), (50, 6, tel[5]), (51, 6, tel[4]), (52, 6, gls[6]),
        (49, 7, tel[5]), (50, 7, tel[4]), (51, 7, tel[3]), (53, 7, tel[5]),
        (54, 8, tel[3]), (49, 8, tel[4]), (51, 8, whi[6]), (52, 8, tel[4]),
        (50, 9, tel[3]), (52, 9, tel[2]), (53, 10, tel[4]), (50, 10, gls[5]),
    ]:
        c.px(ox, oy, oc)

    # Front raised steel side-rail lip (y=15..16) + front side-channel elevation (y=17..21)
    c.hline(3, 60, 15, ibu[6])  # crisp sunlit front rail top edge
    c.hline(3, 60, 16, stl[3])
    c.rect(3, 17, 60, 20, stl[2])
    c.hline(3, 60, 21, kur[0])

    # Roller bearing axle bolts along front beam + hazard chevron end-plates
    for bx in range(8, 56, 6):
        c.px(bx, 18, ibu[6])
        c.px(bx + 1, 18, kur[1])
        c.px(bx, 19, stl[3])
    # Left & Right hazard end-plates on beam (x=4..7 and x=56..59)
    for hx in (4, 5, 6, 56, 57, 58):
        c.px(hx, 18, org[4] if hx % 2 == 0 else kur[1])
        c.px(hx, 19, kur[1] if hx % 2 == 0 else org[4])

    # --- Overhead Optical Laser Ore-Scanner Gantry Arch (x=36..44, y=2..21) ---
    # Rear upright post (x=37..39, y=4..9)
    c.rect(37, 4, 39, 9, kur[0])
    c.vline(38, 4, 8, stl[4])
    # Top 3/4 overhanging scanner bridge head (x=36..44, y=2..7)
    c.rect(36, 2, 44, 7, kur[0])
    c.rect(37, 3, 43, 5, ibu[5])
    c.hline(37, 43, 5, whi[5])  # top-front bevel
    c.hline(37, 43, 6, stl[2])
    c.px(38, 4, grn[4])         # active scan LED
    c.px(40, 4, gls[5])
    # Cyan laser scan curtain hitting the belt at x=40 (y=8..14)
    for ly in range(8, 15):
        c.px(40, ly, gls[6] if ly % 2 == 0 else gls[4])
    # Front upright post clamping onto front conveyor beam (x=41..44, y=6..21)
    c.rect(41, 6, 44, 21, kur[0])
    c.rect(42, 7, 43, 20, stl[4])
    c.vline(42, 7, 20, ibu[6])
    c.px(42, 12, org[4])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w03-ind-press (3x3 = 48x48, Class A)
# Massive yellow-and-slate hydraulic industrial stamping press over steel worktable.
# (In hunter-gate.json, hazard yellow-amber is R["orange"] / R["cha"].)
# ---------------------------------------------------------------------------
def make_ind_press() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    org = R["orange"]
    cha = R["cha"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    grn = R["green"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 45, 46, asp[0])
    c.hline(7, 44, 47, asp[1])

    # --- Top Twin Chrome Hydraulic Accumulator Cylinders & Looped Hoses (y=1..7) ---
    for cx0 in (17, 26):
        c.rect(cx0, 1, cx0 + 4, 7, kur[0])
        c.rect(cx0 + 1, 2, cx0 + 3, 6, ibu[5])
        c.vline(cx0 + 1, 2, 6, whi[6])
        c.hline(cx0 + 1, cx0 + 3, 2, whi[5])
    # Looped dark hydraulic high-pressure hoses at top-right (x=31..36, y=2..6)
    for hx, hy in [(31, 4), (32, 3), (33, 2), (34, 2), (35, 3), (35, 4), (35, 5)]:
        c.px(hx, hy, kur[1])
        c.px(hx, hy + 1, stl[2])

    # --- 1) Massive Upper Hydraulic Crown Head (x=3..44, y=4..18) ---
    c.rect(4, 4, 43, 18, kur[0])
    c.rect(3, 6, 44, 17, kur[0])

    # 3/4 Top Plane of Crown Head (y=5..12 -> 8px deep flat industrial yellow-amber top!)
    c.rect(5, 5, 42, 12, org[3])
    c.rect(4, 6, 43, 11, org[4])
    c.hline(5, 42, 5, org[3])
    c.vline(4, 6, 11, org[5])
    # Central dark-slate hydraulic manifold plate inset on top plane (x=14..33, y=5..10)
    c.rect(14, 5, 33, 10, kur[1])
    c.rect(15, 6, 32, 9, stl[3])
    c.hline(15, 32, 9, ibu[5])
    for bx in (16, 23, 31):
        c.px(bx, 7, whi[6])
    # Crisp sunlit front top bevel of yellow crown (y=12) + front fascia (y=13..17)
    c.hline(4, 43, 12, org[5])
    c.rect(4, 13, 43, 17, org[3])
    c.hline(4, 30, 13, org[4])
    # Hazard black-and-yellow chevron band along bottom lip of crown (y=16..17)
    for hx in range(4, 44):
        c.px(hx, 16, org[4] if (hx // 2) % 2 == 0 else kur[1])
        c.px(hx, 17, kur[1] if (hx // 2) % 2 == 0 else org[3])
    c.hline(4, 43, 18, kur[0])

    # Analog hydraulic pressure dial + status lamps on crown front fascia (x=19..29, y=13..15)
    c.rect(21, 13, 25, 15, kur[0])
    c.rect(22, 13, 24, 15, whi[6])
    c.px(23, 14, red[4])  # pressure needle
    c.px(16, 14, grn[4])  # RUN lamp
    c.px(18, 14, org[5])  # LOAD lamp
    c.px(30, 14, gls[5])  # digital tonnage readout
    c.px(31, 14, gls[5])

    # --- 2) Left & Right Heavy Vertical H-Columns (x=3..11 and x=36..44, y=18..44) ---
    for px0, px1, is_left in ((3, 11, True), (36, 44, False)):
        c.rect(px0, 18, px1, 44, kur[0])
        c.rect(px0 + 1, 19, px1 - 1, 43, org[3] if is_left else org[2])
        c.vline(px0 + 1, 19, 43, org[5] if is_left else org[4])
        c.vline(px1 - 1, 19, 43, org[2] if is_left else org[1])
        # Recessed dark-slate structural I-beam channel down column center
        c.rect(px0 + 3, 20, px1 - 3, 41, kur[1])
        c.vline(px0 + 3, 20, 41, stl[3])
        for ry in (23, 28, 33, 38):
            c.hline(px0 + 3, px1 - 3, ry, stl[4])

    # --- 3) Open Stamping Throat, Chrome Hydraulic Ram & Workpiece (x=12..35, y=19..35) ---
    # Deep rear safety-mesh backguard behind throat so throat reads recessed & 3D
    c.rect(12, 19, 35, 31, kur[0])
    for my in range(20, 30, 2):
        for mx in range(13, 35, 2):
            c.px(mx, my, kur[2])

    # Thick Polished Chrome Hydraulic Piston Ram descending from crown (x=20..27, y=19..25)
    c.rect(19, 19, 28, 25, stl[1])
    c.rect(20, 19, 27, 25, ibu[4])
    c.vline(21, 19, 25, ibu[6])
    c.vline(22, 19, 25, whi[6])  # bright cylindrical chrome reflection!
    c.vline(26, 19, 25, stl[2])

    # Heavy Upper Stamping Die Shoe (x=15..32, y=25..29)
    c.rect(15, 25, 32, 29, kur[0])
    c.rect(16, 26, 31, 28, stl[4])
    c.hline(16, 31, 26, ibu[6])
    c.hline(17, 30, 29, stl[2])

    # --- 4) 3/4 Steel Bolster Worktable & Freshly Stamped Alloy Plate (x=11..36, y=30..44) ---
    # 3/4 Flat Steel Worktable Bed (y=30..35 -> 6px visible top surface between columns!)
    c.rect(11, 30, 36, 36, kur[0])
    c.rect(12, 31, 35, 35, stl[4])
    c.hline(12, 35, 32, kur[2])  # T-slot groove
    c.hline(12, 35, 35, ibu[6])  # crisp sunlit front table lip

    # Gleaming Stamped Titanium Alloy Sheet resting on lower die anvil (x=16..31, y=30..34)
    c.rect(16, 30, 31, 34, stl[1])
    c.rect(17, 31, 30, 33, cwh[4])
    c.hline(18, 29, 31, whi[6])
    # Glowing hot amber stamped indentation in center of alloy plate!
    c.hline(20, 27, 32, org[5])
    c.hline(21, 26, 33, org[4])

    # Heavy Lower Base Pedestal & Hydraulic Sump (x=4..43, y=36..44)
    c.rect(11, 36, 36, 44, kur[0])
    c.rect(12, 37, 35, 43, stl[2])
    c.hline(12, 35, 37, stl[4])
    # Louvered hydraulic pump intake grille (x=15..27, y=39..42)
    c.rect(15, 39, 27, 42, kur[0])
    for gy in (40, 41):
        c.hline(16, 26, gy, stl[3] if gy == 40 else kur[2])
    # Operator yellow-guarded foot-pedal switch protruding at front-right (x=29..34, y=41..45)
    c.rect(29, 41, 34, 45, kur[0])
    c.rect(30, 42, 33, 43, org[4])
    c.hline(30, 33, 42, org[5])
    c.hline(30, 33, 44, cha[4])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w03-ind-silo (3x3 = 48x48, Class A)
# Twin brushed-steel industrial hoppers with discharge chutes and pressure gauges.
# ---------------------------------------------------------------------------
def make_ind_silo() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    cwh = R["coolwhite"]
    org = R["orange"]
    gls = R["glass"]
    red = R["red"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground contact shadows under twin hopper bases
    c.ellipse(13.5, 44.0, 9.5, 2.4, asp[0])
    c.ellipse(35.5, 44.0, 9.5, 2.4, asp[0])
    c.rect(12, 43, 36, 45, asp[1])

    # Upper Crossover Pipe & Catwalk Bridge linking the two silos (x=19..28, y=7..13)
    c.rect(19, 8, 28, 12, kur[0])
    c.hline(20, 27, 9, whi[5])   # top stainless transfer pipe highlight
    c.hline(20, 27, 10, ibu[4])
    c.hline(20, 27, 11, stl[2])
    # Lower equalizer conduit linking silos (x=19..28, y=24..27)
    c.rect(19, 24, 28, 27, kur[0])
    c.hline(20, 27, 25, ibu[5])
    c.hline(20, 27, 26, stl[2])

    # Draw Twin Cylindrical Brushed-Steel Silos: Left (cx=12.5, x=3..22) & Right (cx=34.5, x=25..44)
    for idx_s, (sx0, sx1) in enumerate(((3, 22), (25, 44))):
        w_cyl = sx1 - sx0 + 1  # 20px wide cylinder

        # External A-frame steel support legs (y=29..45)
        c.rect(sx0, 30, sx0 + 2, 45, kur[0])
        c.vline(sx0 + 1, 31, 44, ibu[5])
        c.rect(sx0 - 1, 43, sx0 + 3, 45, kur[0])
        c.hline(sx0, sx0 + 2, 44, stl[4])

        c.rect(sx1 - 2, 30, sx1, 45, kur[0])
        c.vline(sx1 - 1, 31, 44, stl[3])
        c.rect(sx1 - 3, 43, sx1 + 1, 45, kur[0])
        c.hline(sx1 - 2, sx1, 44, stl[3])

        # Conical Hopper Funnel Bottom (y=31..40, tapering from width 18 down to 6)
        for dy in range(10):
            y_cur = 31 + dy
            inset = (dy * 6) // 9
            lx = sx0 + 1 + inset
            rx = sx1 - 1 - inset
            c.px(lx - 1, y_cur, kur[0])
            c.px(rx + 1, y_cur, kur[0])
            span = max(1, rx - lx + 1)
            for dx in range(span):
                t = dx / max(1, span - 1)
                if t < 0.18:
                    col = stl[3]
                elif t < 0.42:
                    col = ibu[6]
                elif t < 0.68:
                    col = ibu[4]
                elif t < 0.88:
                    col = stl[2]
                else:
                    col = stl[3]
                c.px(lx + dx, y_cur, col)

        # Rotary Discharge Chute Valve & Low Collection Pan below cone (y=40..44)
        cx_i = (sx0 + sx1) // 2
        c.rect(cx_i - 3, 40, cx_i + 4, 43, kur[0])
        c.rect(cx_i - 2, 40, cx_i + 3, 42, org[4] if idx_s == 0 else org[3])
        c.px(cx_i - 2, 40, org[5])
        # Floor discharge pan / pipe coupling
        c.rect(cx_i - 4, 43, cx_i + 5, 45, kur[0])
        c.hline(cx_i - 3, cx_i + 4, 44, ibu[5])

        # Main Cylindrical Drum Body (x=sx0..sx1, y=9..31)
        # Smooth 8-zone brushed-platinum cylindrical shading!
        drum_ramp = [
            kur[0],  # 0: left dark steel outline
            stl[3],  # 1
            ibu[5],  # 2
            ibu[6],  # 3
            whi[5],  # 4: specular cylindrical highlight band (top-left sun!)
            whi[6],  # 5: peak sheen
            cwh[4],  # 6
            ibu[6],  # 7
            ibu[5],  # 8
            ibu[4],  # 9
            stl[4],  # 10
            stl[3],  # 11
            stl[3],  # 12
            stl[2],  # 13
            stl[2],  # 14: core shadow
            stl[1],  # 15: deep core shadow
            stl[2],  # 16: subtle bounce light
            stl[3],  # 17: bounce rim
            stl[1],  # 18
            kur[0],  # 19: right dark steel outline
        ]
        for dx in range(w_cyl):
            c.vline(sx0 + dx, 9, 31, drum_ramp[dx])

        # Curved 3/4 Circumferential Stiffening Rib Seams (dipping +1px in center for roundness!)
        for base_y in (17, 24, 30):
            for dx in range(1, w_cyl - 1):
                dip = 1 if 4 <= dx <= 15 else 0
                c.px(sx0 + dx, base_y + dip, stl[1])
                c.px(sx0 + dx, base_y + dip + 1, whi[6] if 3 <= dx <= 7 else ibu[5])

        # Industrial Amber Sector Stripe Band (y=19..20)
        for dx in range(2, w_cyl - 2):
            dip = 1 if 4 <= dx <= 15 else 0
            stripe_col = org[5] if 3 <= dx <= 7 else (org[4] if dx <= 12 else org[2])
            c.px(sx0 + dx, 19 + dip, stripe_col)

        # Vertical Powder Sight-Glass Window + Analog Pressure Gauge on front!
        # Sight glass on left-center (dx=10..11, y=13..22)
        gx = sx0 + 11
        c.rect(gx - 1, 13, gx + 2, 23, kur[1])
        c.vline(gx, 14, 17, gls[2])      # upper headspace
        c.px(gx, 14, gls[5])
        c.vline(gx, 18, 22, cwh[5])      # gleaming refined alloy powder level
        c.vline(gx + 1, 18, 22, ibu[4])

        # Round Analog Pressure Gauge (dx=5..8, y=21..24)
        px_g = sx0 + 5
        c.rect(px_g, 21, px_g + 3, 24, kur[0])
        c.rect(px_g + 1, 22, px_g + 2, 23, whi[6])
        c.px(px_g + 2, 22, red[4] if idx_s == 0 else grn[4])

        # --- 3/4 Elliptical Domed Silo Top Cap (cy=8.0, rx=9.6, ry=4.8) ---
        cx_f = sx0 + 9.5
        c.ellipse(cx_f, 8.2, 9.7, 4.8, kur[0])
        c.ellipse(cx_f, 8.2, 8.7, 4.0, ibu[4])
        c.ellipse(cx_f - 1.2, 7.6, 6.8, 3.0, ibu[6])
        c.ellipse(cx_f - 2.2, 7.2, 4.2, 1.9, whi[5])
        c.ellipse(cx_f - 2.8, 7.0, 2.2, 1.0, whi[6])
        # Front 3/4 curved rim highlight of top dome (y=11..12)
        for dx in range(2, w_cyl - 2):
            dip = 1 if 5 <= dx <= 14 else 0
            c.px(sx0 + dx, 11 + dip, whi[5] if dx < 10 else ibu[5])
            c.px(sx0 + dx, 12 + dip, stl[2])

        # Bolted Top Inspection Manway Hatch & Relief Valve Stem (y=2..7)
        c.rect(cx_i - 2, 4, cx_i + 3, 7, kur[0])
        c.rect(cx_i - 1, 5, cx_i + 2, 6, whi[5])
        c.px(cx_i, 2, kur[0])
        c.px(cx_i, 3, org[4])  # pressure relief valve cap

    return c


# ---------------------------------------------------------------------------
# 5. sf-w03-ind-pipe-v (2x3 = 32x48, Class A)
# Vertical cluster of insulated slate-and-orange factory ducts with flanged joints.
# ---------------------------------------------------------------------------
def make_ind_pipe_v() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    org = R["orange"]
    aka = R["aka"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    gls = R["glass"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(17.0, 44.5, 13.0, 2.5, asp[0])
    c.rect(5, 43, 29, 46, asp[0])

    # --- Heavy 3/4 Bolted Steel Floor Manifold Baseplate (x=3..28, y=38..45) ---
    c.rect(4, 38, 27, 45, kur[0])
    c.rect(3, 39, 28, 44, kur[0])
    # 3/4 flat top deck of baseplate (y=39..42 -> 4px deep top plane)
    c.rect(4, 39, 27, 42, stl[4])
    c.hline(5, 26, 39, ibu[5])
    c.hline(4, 27, 42, ibu[6])  # front top bevel
    c.rect(4, 43, 27, 44, stl[2])  # front thickness
    # Corner anchor bolts
    for bx, by in [(5, 40), (26, 40), (5, 41), (26, 41)]:
        c.px(bx, by, whi[5])

    # --- Pipe B (Rear-Right Large Slate-Steel Exhaust/Steam Duct: x=16..26, y=2..41) ---
    b_ramp = [kur[0], stl[3], ibu[5], ibu[6], whi[5], ibu[5], stl[4], stl[3], stl[2], stl[1], kur[0]]
    for dx in range(11):
        c.vline(16 + dx, 5, 40, b_ramp[dx])
    # 3/4 Open Top Flanged Collar of Pipe B (cx=21.0, cy=4.5)
    c.ellipse(21.0, 4.5, 5.8, 2.6, kur[0])
    c.ellipse(21.0, 4.5, 4.9, 1.9, ibu[5])
    c.ellipse(21.0, 4.3, 3.2, 1.1, kur[1])  # dark hollow duct bore!
    c.hline(17, 25, 6, whi[5])
    # Stainless corrugated expansion bellows on Pipe B (y=19..23)
    for by in (19, 21, 23):
        c.hline(15, 27, by, kur[0])
        c.hline(16, 26, by + 1, ibu[6])
    # Heavy bolted flanges on Pipe B (y=12..14 and y=33..35)
    for fy in (12, 33):
        c.rect(15, fy, 27, fy + 2, kur[0])
        c.hline(16, 26, fy + 1, ibu[5])
        c.px(17, fy + 1, whi[6])
        c.px(24, fy + 1, stl[2])
    # Base collar ring on deck
    c.hline(16, 26, 41, stl[2])

    # --- Pipe A (Front-Left Thick Insulated Orange-Amber Thermal Duct: x=4..15, y=5..42) ---
    a_ramp = [
        kur[0], org[2], org[4], org[5], whi[5], org[5], org[4], org[3], org[2], aka[2], org[1], kur[0]
    ]
    for dx in range(12):
        c.vline(4 + dx, 8, 41, a_ramp[dx])
    # 3/4 Open Top Insulated Collar of Pipe A (cx=9.5, cy=7.5)
    c.ellipse(9.5, 7.5, 6.2, 2.8, kur[0])
    c.ellipse(9.5, 7.5, 5.2, 2.0, org[4])
    c.ellipse(9.2, 7.4, 4.4, 1.6, org[5])
    c.ellipse(9.5, 7.3, 2.8, 1.0, kur[1])  # inner dark steam bore!
    c.hline(5, 14, 9, org[5])
    c.hline(5, 14, 10, org[2])

    # 3 Heavy Bolted Slate Flange Collars clamping Pipe A (y=15..17, y=26..28, y=36..38)
    for fy in (15, 26, 36):
        c.rect(3, fy, 16, fy + 2, kur[0])
        c.hline(4, 15, fy + 1, stl[4])
        c.hline(5, 10, fy + 1, ibu[6])
        for bx in (5, 9, 13):
            c.px(bx, fy + 1, whi[6])
    c.hline(4, 15, 42, kur[1])

    # --- Structural Steel Unistrut Clamp Bracket binding both pipes (x=3..27, y=29..31) ---
    c.rect(3, 29, 27, 31, kur[0])
    c.hline(4, 26, 30, ibu[5])
    c.px(6, 30, whi[6])
    c.px(15, 30, whi[6])
    c.px(24, 30, stl[3])

    # --- Foreground Slim Cryo/Telemetry Conduit (x=13..17, y=11..42) ---
    c.vline(13, 11, 42, kur[0])
    c.vline(14, 11, 42, whi[6])
    c.vline(15, 11, 42, ibu[5])
    c.vline(16, 11, 42, stl[2])
    c.vline(17, 11, 42, kur[0])
    # Top elbow feeding into Pipe B at y=10..12
    c.rect(14, 10, 18, 12, ibu[5])
    c.hline(14, 17, 10, whi[6])
    # Glowing cyan coolant flow sight-glass section (y=20..24)
    c.rect(14, 20, 16, 24, gls[2])
    c.vline(14, 20, 24, gls[6])
    c.vline(15, 21, 23, gls[4])

    # Round Analog Pressure Gauge on Left Pipe (x=6..10, y=20..24) + Red Handwheel Valve on Right (x=23..29, y=23..29)
    c.rect(6, 20, 10, 24, kur[0])
    c.rect(7, 21, 9, 23, whi[6])
    c.px(8, 22, red[4])
    c.px(7, 21, gls[5])

    # Crimson Shutoff Valve Handwheel projecting on right side (x=24..29, y=23..28)
    c.hline(22, 24, 25, stl[4])  # valve stem
    c.rect(25, 23, 29, 28, red[0])
    c.rect(26, 24, 28, 27, red[4])
    c.px(26, 24, red[5])
    c.px(27, 25, kur[0])  # wheel spoke gap
    c.px(27, 26, stl[5])  # center nut

    return c


# ---------------------------------------------------------------------------
# 6. sf-w03-ind-robot (2x2 = 32x32, Class A)
# Low-slung automated factory AGV flatbed loaded with shining titanium ingots.
# ---------------------------------------------------------------------------
def make_ind_robot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    org = R["orange"]
    whi = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    grn = R["green"]
    nav = R["navy"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Ground contact shadow underneath low-slung AGV chassis
    c.ellipse(16.0, 28.0, 13.5, 2.4, asp[0])
    c.rect(4, 27, 28, 29, asp[0])

    # Rugged Omni-Drive Rubber Wheels peeking under front & rear corners (y=25..29)
    for wx0 in (5, 22):
        c.rect(wx0, 25, wx0 + 4, 29, kur[0])
        c.rect(wx0 + 1, 26, wx0 + 3, 28, kur[2])
        c.px(wx0 + 1, 27, stl[3])  # tread rib
        c.px(wx0 + 3, 27, kur[1])

    # --- AGV Chamfered Octagonal Chassis & Flatbed Deck (x=2..29, y=12..27) ---
    c.rect(4, 12, 27, 27, kur[0])
    c.rect(2, 14, 29, 25, kur[0])
    c.rect(3, 13, 28, 26, kur[0])

    # 3/4 Flatbed Top Deck Perimeter & Dark Non-Slip Cargo Bed (y=13..20)
    c.rect(4, 13, 27, 20, stl[3])
    c.rect(3, 14, 28, 19, stl[4])
    # Yellow-amber corner bumper pads on 3/4 top corners!
    for bx0, bx1 in ((3, 6), (25, 28)):
        c.hline(bx0, bx1, 14, org[4])
        c.hline(bx0, bx1, 19, org[5])
    # Recessed dark cargo bed (x=6..25, y=14..18)
    c.rect(6, 14, 25, 18, kur[1])

    # Rear-Left Autonomous Telemetry Mast & Glowing Amber Strobe Beacon (x=4..7, y=4..14)
    c.rect(4, 5, 7, 14, kur[0])
    c.vline(5, 8, 13, ibu[5])
    c.vline(6, 8, 13, stl[3])
    # Glowing amber warning strobe dome at top (y=4..7)
    c.rect(4, 4, 7, 7, org[1])
    c.rect(5, 5, 6, 6, org[5])
    c.px(5, 5, whi[6])

    # --- Loaded Cargo: 2-Tier Stack of Gleaming Titanium Ingots (x=8..25, y=6..18) ---
    # Bottom Tier: 2 wide long titanium bars (left x=8..16, right x=17..25, y=11..18)
    for ix0, ix1 in ((8, 16), (17, 25)):
        c.rect(ix0, 11, ix1, 18, stl[1])
        # 3/4 Top plane of ingot (y=12..15)
        c.rect(ix0 + 1, 12, ix1 - 1, 15, cwh[4])
        c.hline(ix0 + 1, ix1 - 1, 15, whi[6])
        # Trapezoidal gleaming front end-face (y=16..17)
        c.rect(ix0 + 1, 16, ix1 - 1, 17, ibu[5])
        c.px(ix0 + 1, 16, whi[5])

    # Upper Tier: 2 centered gleaming platinum-titanium bars (x=9..16 and x=17..24, y=6..13)
    for ix0, ix1 in ((9, 16), (17, 24)):
        c.rect(ix0, 6, ix1, 13, stl[1])
        # Broad 3/4 sunlit top plane (y=7..10 -> 4px flat top!)
        c.rect(ix0 + 1, 7, ix1 - 1, 10, cwh[5])
        c.hline(ix0 + 1, ix1 - 2, 8, whi[6])  # bright metallic specular streak
        c.hline(ix0 + 1, ix1 - 1, 10, whi[6])  # crisp front top bevel
        # Beveled front end-face (y=11..12)
        c.rect(ix0 + 1, 11, ix1 - 1, 12, ibu[5])
        c.px(ix1 - 1, 12, stl[3])

    # Cargo Hold-Down Tension Strap across ingots (x=16..17, y=6..18) with orange ratchet
    c.vline(16, 7, 18, nav[1])
    c.vline(17, 7, 18, blu[3])
    c.rect(16, 13, 17, 14, org[5])

    # --- AGV Front Bumper, LIDAR Laser Eye & Battery Strip (y=20..26) ---
    c.hline(4, 27, 20, ibu[6])  # crisp front deck lip
    c.rect(3, 21, 28, 25, stl[2])
    c.hline(4, 27, 26, kur[0])

    # Left & Right Yellow-and-Slate Hazard Bumper Corners (x=3..8 and x=23..28, y=21..25)
    for py in range(21, 25):
        for px_l in range(3, 8):
            c.px(px_l, py, org[4] if (px_l + py) % 2 == 0 else kur[1])
        for px_r in range(24, 29):
            c.px(px_r, py, org[3] if (px_r + py) % 2 == 0 else kur[1])

    # Central Recessed Cyan LIDAR Navigation Sensor Visor (x=10..21, y=21..24)
    c.rect(9, 21, 22, 24, kur[0])
    c.rect(10, 22, 21, 23, gls[1])
    c.hline(12, 19, 22, gls[5])
    c.px(14, 22, whi[6])
    c.px(15, 22, gls[6])
    # Green 3-bar battery status LED on right of visor
    c.px(20, 23, grn[4])
    c.px(21, 23, grn[5])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w03-ind-ctrl (2x2 = 32x32, Class A)
# Rugged yellow-trimmed industrial control pedestal with emergency red stop button.
# ---------------------------------------------------------------------------
def make_ind_ctrl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    org = R["orange"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.5, 28.5, 12.0, 2.2, asp[0])
    c.rect(6, 27, 27, 29, asp[0])

    # Armored Yellow Floor Cable Conduit feeding into left side of pedestal (x=2..8, y=20..27)
    for cx_c, cy_c in [(3, 27), (3, 26), (3, 25), (4, 23), (4, 22), (5, 21), (6, 21), (7, 21)]:
        c.px(cx_c, cy_c, org[4])
        c.px(cx_c + 1, cy_c, kur[0])
        c.px(cx_c - 1, cy_c, kur[0])

    # --- Bolted Octagonal Steel Base Flange (x=5..26, y=24..29) ---
    c.rect(6, 24, 25, 29, kur[0])
    c.rect(5, 25, 26, 28, kur[0])
    c.rect(6, 25, 25, 27, stl[4])
    c.hline(6, 25, 27, ibu[6])
    c.hline(6, 25, 28, stl[2])
    for bx in (7, 12, 19, 24):
        c.px(bx, 26, whi[5])

    # --- Armored Pedestal Column (x=8..23, y=16..26) ---
    c.rect(8, 16, 23, 26, kur[0])
    c.rect(9, 17, 22, 25, stl[2])
    c.vline(9, 17, 25, ibu[5])
    # Vertical hazard-amber armor trim ribs on column flanks
    c.vline(10, 17, 25, org[4])
    c.vline(21, 17, 25, org[3])
    # Recessed ventilation louvers & maintenance keylatch on front column
    for ly in (19, 21, 23):
        c.hline(12, 19, ly, kur[0])
        c.hline(12, 19, ly + 1, stl[3])
    c.px(18, 18, ibu[6])  # cabinet key cylinder

    # --- Wide Slanted 3/4 HMI Control Console Head (x=3..28, y=3..17) ---
    c.rect(4, 3, 27, 17, kur[0])
    c.rect(3, 4, 28, 16, kur[0])

    # Rugged Yellow-Amber Protective Bumper Frame around 3/4 Slanted Top (y=4..14 -> 11px deep top!)
    c.rect(4, 4, 27, 14, org[4])
    c.hline(5, 26, 4, org[3])   # rear top edge
    c.vline(4, 5, 13, org[5])   # sunlit left bumper guard
    c.vline(27, 5, 13, org[2])  # shaded right bumper guard
    c.hline(4, 27, 14, org[5])  # bright sunlit front bumper lip!

    # Dark-Slate Recessed Operator Deck inside Bezel (x=6..25, y=5..13)
    c.rect(6, 5, 25, 13, kur[1])

    # 1) Dust-Proof Industrial Touchscreen Display on Left (x=7..18, y=6..12)
    c.rect(7, 6, 18, 12, gls[0])
    c.rect(8, 7, 17, 11, gls[2])
    # Crisp factory telemetry UI: cyan line chart, green bar, amber alert widget
    c.hline(9, 16, 7, gls[4])
    c.px(9, 10, grn[4])
    c.px(10, 9, grn[5])
    c.px(11, 10, gls[5])
    c.px(12, 8, gls[6])
    c.px(13, 9, gls[5])
    c.rect(15, 9, 16, 10, org[4])
    # Diagonal glass specular highlight
    c.px(8, 7, whi[6])
    c.px(9, 8, gls[6])

    # 2) Physical Controls & Prominent Emergency Red Mushroom Stop Button on Right (x=19..25, y=6..12)
    # Upper green START & blue MODE illuminated pushbuttons (y=6..7)
    c.px(20, 6, grn[5])
    c.px(20, 7, grn[3])
    c.px(23, 6, blu[5])
    c.px(23, 7, blu[3])

    # Bright Yellow Safety Collar + Raised 3D Red Emergency Stop Button (x=20..24, y=8..12)
    c.rect(20, 9, 24, 12, org[5])   # yellow E-stop safety ring
    c.rect(20, 8, 24, 11, red[1])   # mushroom cap shadow rim
    c.rect(21, 8, 23, 10, red[4])   # raised crimson mushroom cap
    c.px(21, 8, red[5])             # top-left highlight
    c.px(22, 8, whi[6])             # crisp specular dot!
    c.px(23, 10, red[2])

    # Front Console Fascia & Brushed-Steel Wrist Rest Bar (y=15..16)
    c.hline(4, 27, 15, stl[3])
    c.hline(6, 25, 15, ibu[6])  # padded/brushed operator wrist rail
    c.hline(4, 27, 16, kur[0])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w03-ind-ingot (2x2 = 32x32, Class A)
# Steel pallet neatly stacked with gleaming metallic alloy bars strapped tight.
# ---------------------------------------------------------------------------
def make_ind_ingot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    cwh = R["coolwhite"]
    org = R["orange"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 30, 30, asp[0])
    c.hline(3, 29, 27, asp[0])

    # --- Heavy-Duty Industrial Steel Forklift Skid Pallet (x=2..29, y=21..29) ---
    c.rect(2, 21, 29, 29, kur[0])
    # 3/4 Pallet Upper Deck & Corner Hazard Lugs (y=21..24)
    c.rect(3, 22, 28, 24, stl[4])
    c.hline(3, 28, 24, ibu[6])  # front steel deck edge
    # Yellow-amber corner alignment lugs at left & right of skid
    c.rect(2, 21, 4, 24, kur[0])
    c.rect(3, 22, 4, 23, org[4])
    c.rect(27, 21, 29, 24, kur[0])
    c.rect(27, 22, 28, 23, org[3])

    # Pallet Front Elevation with Twin Dark Forklift Tine Entry Pockets (y=25..28)
    c.rect(3, 25, 28, 28, stl[2])
    for fx0, fx1 in ((6, 12), (19, 25)):
        c.rect(fx0, 25, fx1, 27, kur[0])     # deep recessed tine tunnel
        c.hline(fx0, fx1, 28, stl[4])        # sunlit bottom steel runner lip

    # --- 3-Tier Interlocking Stack of Gleaming Titanium Alloy Ingots (x=4..27, y=5..22) ---
    # Tier 1 (Bottom row, 4 bars side-by-side: x=4..9, 10..15, 16..21, 22..27, y=17..22)
    for bx0 in (4, 10, 16, 22):
        bx1 = bx0 + 5
        c.rect(bx0, 17, bx1, 22, stl[1])
        c.hline(bx0 + 1, bx1 - 1, 18, whi[5])  # top lip peeking out
        c.rect(bx0 + 1, 19, bx1 - 1, 21, ibu[4])
        c.px(bx0 + 1, 19, ibu[6])
        c.px(bx1 - 1, 21, stl[2])

    # Tier 2 (Middle row, 4 bars slightly stepped: x=4..9, 10..15, 16..21, 22..27, y=12..17)
    for bx0 in (4, 10, 16, 22):
        bx1 = bx0 + 5
        c.rect(bx0, 12, bx1, 17, stl[1])
        c.hline(bx0 + 1, bx1 - 1, 13, whi[6])  # crisp sunlit bar bevel
        c.rect(bx0 + 1, 14, bx1 - 1, 16, ibu[5])
        c.px(bx0 + 1, 14, whi[5])
        c.px(bx1 - 1, 16, stl[3])

    # Tier 3 (Top 3/4 Row: 4 full-depth 3/4 trapezoidal alloy ingots showing 6px top plane! y=5..12)
    for bi, bx0 in enumerate((4, 10, 16, 22)):
        bx1 = bx0 + 5
        c.rect(bx0, 5, bx1, 12, stl[1])
        # 3/4 Flat Brushed-Titanium Top Surface (y=6..10 -> 5px visible flat top!)
        c.rect(bx0 + 1, 6, bx1 - 1, 10, cwh[4] if bi < 3 else ibu[5])
        c.vline(bx0 + 1, 6, 10, whi[5])
        # Diagonal metallic sheen across top of each ingot
        c.px(bx0 + 2, 7, whi[6])
        c.px(bx0 + 3, 8, whi[6])
        c.hline(bx0 + 1, bx1 - 1, 10, whi[6])  # front top chamfer highlight
        # Front Trapezoidal End-Face of top ingots (y=11..12)
        c.hline(bx0 + 1, bx1 - 1, 11, ibu[5])
        c.px(bx0 + 2, 11, blu[3])  # stamped foundry assay mark

    # --- Twin Heavy Industrial Tension Straps & Orange Crimp Ratchets (x=8..9 and x=22..23) ---
    for sx in (8, 22):
        # Top strap running front-to-back across 3/4 top plane (y=5..10)
        c.vline(sx, 5, 10, nav[1])
        c.vline(sx + 1, 5, 10, blu[3])
        # Front vertical strap running down all 3 tiers into pallet deck (y=11..23)
        c.vline(sx, 11, 23, nav[0])
        c.vline(sx + 1, 11, 23, nav[2])
        # Heavy orange-amber tension ratchet buckle on front face (y=14..17)
        c.rect(sx, 14, sx + 1, 17, org[3])
        c.px(sx, 14, org[5])
        c.px(sx + 1, 15, org[4])

    # Crisp white/cyan inventory barcode manifest tag clipped on front-left tier (x=11..15, y=15..18)
    c.rect(11, 15, 15, 18, stl[1])
    c.rect(12, 16, 14, 17, whi[6])
    c.px(13, 16, gls[4])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w03-ind-fence (4x2 = 64x32, Class A)
# Sturdy industrial steel mesh safety barrier with yellow hazard kickplate.
# ---------------------------------------------------------------------------
def make_ind_fence() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    org = R["orange"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow strips under posts & barrier line
    c.hline(3, 61, 29, asp[0])
    for px0 in (1, 20, 39, 57):
        c.rect(px0 + 1, 28, px0 + 6, 30, asp[0])

    # --- 1) 3/4 Tubular Brushed-Steel Top Handrail (x=3..60, y=5..8) ---
    c.hline(3, 60, 5, kur[0])
    c.hline(3, 60, 6, whi[5])   # bright sunlit cylindrical top ridge
    c.hline(3, 60, 7, ibu[5])   # front cylindrical curve
    c.hline(3, 60, 8, kur[1])   # underside shadow

    # --- 2) Three See-Through Steel Wire-Mesh Safety Bays (y=9..20) ---
    # Bays: Left (x=6..20), Center (x=25..38), Right (x=43..57)
    for bx0, bx1 in ((6, 20), (25, 38), (43, 57)):
        # Inner steel channel frame around mesh panel
        c.frame(bx0, 9, bx1, 20, kur[1])
        c.hline(bx0 + 1, bx1 - 1, 9, stl[3])
        c.hline(bx0 + 1, bx1 - 1, 20, stl[4])
        # Crisp woven galvanized steel mesh leaving genuine 2x2 transparent apertures!
        for my in range(10, 20):
            for mx in range(bx0 + 1, bx1):
                is_v_wire = (mx - bx0) % 3 == 0
                is_h_wire = (my - 9) % 3 == 0
                if is_v_wire and is_h_wire:
                    c.px(mx, my, whi[5])  # bright wire weld intersection knot
                elif is_v_wire:
                    c.px(mx, my, ibu[5])
                elif is_h_wire:
                    c.px(mx, my, stl[3])
                else:
                    c.px(mx, my, None)    # true transparent mesh opening!

    # Industrial "CAUTION" Hazard Sign Placard bolted onto Center Mesh Bay (x=28..35, y=12..17)
    c.rect(28, 12, 35, 17, kur[0])
    c.rect(29, 13, 34, 16, whi[6])
    c.hline(29, 34, 13, org[4])  # amber warning header bar
    c.px(30, 15, org[4])         # tiny hazard triangle icon
    c.px(31, 14, org[5])
    c.px(33, 15, kur[2])

    # --- 3) Yellow-and-Slate Diagonal Hazard Kickplate along Bottom (x=5..58, y=21..26) ---
    c.rect(5, 20, 58, 27, kur[0])
    # 3/4 Kickplate top ledge (y=21 -> 1px sunlit top lip!)
    c.hline(6, 57, 21, org[5])
    # Bold 45-degree yellow-amber & dark-slate hazard chevrons (y=22..26)
    for ky in range(22, 27):
        for kx in range(6, 58):
            band = ((kx + ky) // 3) % 2
            if band == 0:
                c.px(kx, ky, org[5] if ky == 22 else org[4])
            else:
                c.px(kx, ky, kur[2] if ky == 22 else kur[1])

    # --- 4) Four Heavy Square Yellow-Amber Stanchion Posts & Bolted Baseplates ---
    for pi, px0 in enumerate((2, 21, 39, 58)):
        px1 = px0 + 3
        # Bolted 3/4 floor footplate (x=px0-1..px1+1, y=26..29)
        c.rect(px0 - 1, 26, px1 + 1, 29, kur[0])
        c.hline(px0, px1, 27, ibu[5])
        c.hline(px0, px1, 28, stl[3])
        c.px(px0, 27, whi[6])
        c.px(px1, 27, stl[2])

        # Square vertical post (y=4..27)
        c.rect(px0, 4, px1, 27, kur[0])
        # 3/4 Square Top Cap of Post (y=4..7 -> 4px visible top cap)
        c.rect(px0 + 1, 5, px1 - 1, 6, org[4])
        c.hline(px0 + 1, px1 - 1, 7, org[5])  # crisp front cap edge
        # Front vertical post shaft (y=8..26)
        c.vline(px0 + 1, 8, 26, org[5])       # sunlit left face
        c.vline(px0 + 2, 8, 26, org[3])       # shaded right face
        # Dark steel rail clamp collars at y=8 and y=20
        c.hline(px0 + 1, px1 - 1, 8, kur[1])
        c.hline(px0 + 1, px1 - 1, 20, kur[1])

        # Glowing Amber Safety Strobe Beacon atop Left End-Post (pi == 0)
        if pi == 0:
            c.rect(2, 1, 5, 4, kur[0])
            c.rect(3, 2, 4, 3, org[5])
            c.px(3, 2, whi[6])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w03-ind-spark-dc (2x2 = 32x32, Class C, decal=True)
# Walkable industrial floor decal of weld scorch marks and metallic shavings.
# Lies completely flat on deck — zero vertical extrusion, zero drop shadow.
# ---------------------------------------------------------------------------
def make_ind_spark_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    tar = R["tarmac"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    org = R["orange"]
    til = R["tile"]
    cwh = R["coolwhite"]

    # Organic outer soot & heat-discoloration halo (irregular flat lobes, calm deck contrast)
    c.ellipse(14.0, 15.5, 9.8, 7.2, tar[2])
    c.ellipse(19.5, 18.0, 7.8, 5.8, tar[2])
    c.ellipse(10.5, 19.5, 5.5, 3.8, tar[3])

    # Carve organic ragged outer notches & radial plasma-torch soot streaks
    for nx, ny in [
        (4, 15), (5, 11), (14, 8), (23, 12), (27, 18), (24, 23), (15, 23), (6, 21),
    ]:
        c.px(nx, ny, None)
    for sx, sy, sc in [
        (4, 13, tar[3]), (5, 14, tar[2]), (8, 9, tar[3]), (17, 8, tar[3]),
        (25, 14, tar[3]), (27, 17, tar[2]), (26, 21, tar[3]), (19, 24, tar[3]),
        (11, 24, tar[3]), (5, 18, tar[3]),
    ]:
        c.px(sx, sy, sc)

    # Mid carbonized weld-char & oxidized blue-temper steel ring
    c.ellipse(13.8, 15.5, 6.8, 4.8, asp[1])
    c.ellipse(19.5, 18.2, 5.2, 3.8, asp[1])
    for ox, oy, oc in [
        (9, 13, til[1]), (10, 12, til[2]), (17, 12, cha[2]), (18, 13, til[1]),
        (23, 16, cha[2]), (22, 21, til[1]), (15, 20, cha[2]), (8, 18, til[1]),
    ]:
        c.px(ox, oy, oc)

    # Focal Plasma-Arc Scorch Pits (flat vitrified char centers + dull cooling slag beads)
    c.ellipse(13.2, 15.2, 3.6, 2.5, asp[0])
    c.ellipse(19.5, 18.2, 2.8, 2.0, asp[0])
    for bx, by, bc in [
        (13, 15, cha[2]), (14, 15, org[2]), (12, 16, cha[3]),
        (19, 18, cha[2]), (20, 18, org[2]), (16, 17, cha[3]),
    ]:
        c.px(bx, by, bc)

    # Curled Brushed-Titanium Lathe Swarf Shavings & Alloy Cutoffs scattered flat on deck
    # Curl 1 (top-left C-curl)
    for px_s, py_s, sc in [
        (7, 11, stl[4]), (8, 10, ibu[6]), (9, 10, cwh[4]), (9, 11, stl[3]),
    ]:
        c.px(px_s, py_s, sc)
    # Curl 2 (upper-right spiral shaving)
    for px_s, py_s, sc in [
        (20, 10, stl[3]), (21, 9, ibu[5]), (22, 10, cwh[4]), (22, 11, ibu[4]), (21, 11, kur[2]),
    ]:
        c.px(px_s, py_s, sc)
    # Curl 3 (lower-left metallic turning)
    for px_s, py_s, sc in [
        (8, 20, ibu[5]), (9, 21, cwh[4]), (10, 21, stl[4]), (10, 20, kur[2]),
    ]:
        c.px(px_s, py_s, sc)
    # Curl 4 (center-bottom bright titanium chip)
    for px_s, py_s, sc in [
        (15, 21, stl[3]), (16, 22, ibu[6]), (17, 22, cwh[4]), (17, 21, stl[4]),
    ]:
        c.px(px_s, py_s, sc)
    # Curl 5 (right edge alloy shaving + warm brass/copper weld spatter pellets)
    for px_s, py_s, sc in [
        (24, 19, ibu[5]), (25, 19, cwh[4]), (25, 20, stl[3]),
        (15, 13, ibu[5]), (16, 14, stl[4]),
        (11, 18, cha[5]), (22, 15, cha[4]), (18, 16, ibu[6]),
        (6, 16, stl[4]), (23, 22, stl[4]), (13, 12, cha[4]),
    ]:
        c.px(px_s, py_s, sc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w03-ind-smelt", 3, 3, "Class A", make_ind_smelt),
    ("sf-w03-ind-conv", 4, 2, "Class A", make_ind_conv),
    ("sf-w03-ind-press", 3, 3, "Class A", make_ind_press),
    ("sf-w03-ind-silo", 3, 3, "Class A", make_ind_silo),
    ("sf-w03-ind-pipe-v", 2, 3, "Class A", make_ind_pipe_v),
    ("sf-w03-ind-robot", 2, 2, "Class A", make_ind_robot),
    ("sf-w03-ind-ctrl", 2, 2, "Class A", make_ind_ctrl),
    ("sf-w03-ind-ingot", 2, 2, "Class A", make_ind_ingot),
    ("sf-w03-ind-fence", 4, 2, "Class A", make_ind_fence),
    ("sf-w03-ind-spark-dc", 2, 2, "Class C (decal)", make_ind_spark_dc),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF03 Orbital Plaza & Industry - Batch sf03_b03 Refinery, Ore Factory & Conveyor (4x QA + 1x | hunter-gate.json)",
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

        short_id = item_id.replace("sf-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
