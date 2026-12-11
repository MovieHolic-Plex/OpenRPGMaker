#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for HG01 batch hg01_b06.

Slug: hg01_association_guild_hq / Batch: hg01_b06
Title: 헌터 전용 병원·힐러 회복실 (10)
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
# 1. hg-w01-med-pod (3x3 = 48x48, Class A)
# Sleek curved glass-and-white recovery chamber glowing with soft cyan mist.
# ---------------------------------------------------------------------------
def make_med_pod() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.ellipse(25.0, 43.0, 17.0, 3.8, asp[0])

    # --- 1) Curved Clinical-White & Titanium Pod Base Dais (x=8..39, y=34..45) ---
    c.chamfer_rect(8, 35, 39, 44, 4, stl[1])
    c.chamfer_rect(9, 36, 38, 41, 3, cwh[4])      # 6px 3/4 white clinical base deck
    c.hline(12, 35, 41, whi[6])                   # crisp front base lip
    c.rect(11, 42, 36, 43, stl[3])
    c.hline(15, 32, 42, tel[5])                   # glowing cyan-teal recovery status strip

    # --- 2) Upright/Angled Curved Recovery Capsule Body (x=10..35, y=3..38) ---
    c.chamfer_rect(10, 3, 35, 38, 4, stl[1])

    # 7px deep 3/4 Elliptical Porcelain-White Dome Crown Cap (y=4..10)
    c.chamfer_rect(11, 4, 34, 10, 3, cwh[5])
    c.hline(14, 31, 4, cwh[3])
    c.rect(15, 6, 30, 8, whi[6])
    # Teal Healer Cross Emblem on top brow of capsule (x=21..24, y=6..8)
    c.hline(21, 24, 7, tel[4])
    c.vline(22, 6, 8, tel[4])
    c.hline(12, 33, 10, whi[6])                   # crisp 1px front dome lip

    # Curved White Structural Side Cheeks (x=11..13, x=32..34, y=11..36)
    c.rect(11, 11, 13, 36, whi[5])
    c.vline(11, 11, 36, whi[6])
    c.rect(32, 11, 34, 36, cwh[3])

    # --- 3) Curved Glass Recovery Canopy Glowing with Soft Cyan-Teal Mist (x=14..31, y=11..33) ---
    c.chamfer_rect(14, 11, 31, 33, 2, gls[3])
    c.chamfer_rect(15, 12, 30, 32, 1, gls[4])
    # Ergonomic white headrest & contoured medical cushion visible inside mist (x=18..27, y=14..30)
    c.rect(19, 14, 26, 17, cwh[5])                # inner head pillow
    c.rect(18, 19, 27, 29, gls[5])
    # Soft swirling cyan-teal mana regeneration mist bands inside glass!
    c.ellipse(22.5, 22.0, 5.5, 4.0, gls[6])
    c.hline(17, 27, 20, tel[5])
    c.hline(19, 26, 24, whi[6])
    c.hline(18, 28, 28, tel[5])
    # Crisp curved glass canopy specular highlight on top-left
    c.vline(15, 13, 24, whi[6])
    c.vline(16, 13, 19, whi[6])

    # Lower White Pod Seal Collar (y=34..37)
    c.rect(13, 34, 32, 37, cwh[4])
    c.hline(13, 32, 34, whi[6])

    # --- 4) Side Diagnostic Telemetry Arm Mounted on Right of Capsule (x=35..42, y=19..29) ---
    c.hline(35, 37, 25, ibu[5])                   # support bracket
    c.rect(37, 19, 42, 27, stl[1])
    c.rect(38, 20, 41, 25, ink[0])
    c.hline(38, 41, 21, fol[5])                   # green vital trace
    c.hline(38, 40, 23, gls[6])                   # cyan mana recovery bar

    return c


# ---------------------------------------------------------------------------
# 2. hg-w01-med-bed (3x2 = 48x32, Class B)
# Modern motorized hospital bed with crisp white sheets and blue mana-strip.
# ---------------------------------------------------------------------------
def make_med_bed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Ground contact shadow under motorized bed frame & casters
    c.rect(4, 28, 45, 30, asp[0])

    # --- 1) Motorized Steel Undercarriage & Locking Medical Casters (y=22..29) ---
    c.rect(8, 23, 39, 26, stl[2])                 # recessed hydraulic lift base
    c.hline(10, 37, 25, ibu[5])
    for wx in (5, 41):
        c.rect(wx, 25, wx + 2, 29, stl[1])
        c.px(wx + 1, 26, whi[6])                  # white clinical wheel hub
        c.px(wx + 1, 28, gls[5])                  # caster brake tab

    # --- 2) Left Headboard & Right Footboard in 3/4 Perspective ---
    # Contoured White Headboard on Left (x=3..8, y=4..25)
    c.chamfer_rect(3, 4, 8, 25, 1, stl[1])
    c.rect(4, 5, 7, 8, whi[6])                    # 4px 3/4 headboard top cap
    c.rect(4, 9, 7, 24, cwh[4])
    c.vline(4, 5, 24, whi[6])
    c.vline(6, 8, 20, gls[6])                     # glowing blue healer-mana infusion strip!

    # Lower White Footboard on Right with Patient Chart Clip (x=40..44, y=9..25)
    c.chamfer_rect(40, 9, 44, 25, 1, stl[1])
    c.rect(41, 10, 43, 13, whi[6])                # 4px 3/4 footboard top cap
    c.rect(41, 14, 43, 24, cwh[3])
    c.rect(41, 16, 42, 20, gls[5])                # digital chart / mana tag

    # --- 3) 11px Deep 3/4 Hospital Mattress: Crisp White Sheets, Pillow & Blue Blanket (x=8..40, y=8..23) ---
    c.rect(8, 8, 40, 23, stl[2])
    # Crisp White Fitted Sheet & Fluffy White Pillow on Left (x=8..22, y=9..18)
    c.rect(8, 9, 23, 18, whi[5])
    c.hline(8, 23, 9, cwh[3])
    # Plump white recovery pillow resting against headboard (x=9..15, y=10..17)
    c.chamfer_rect(9, 10, 15, 17, 1, cwh[3])
    c.rect(10, 11, 14, 16, whi[6])

    # Neatly Folded Pale-Blue / Cyan Healer Blanket Covering Right Half (x=22..39, y=9..18)
    c.rect(22, 9, 39, 18, gls[5])
    c.vline(22, 9, 18, whi[6])                    # crisp folded white top-sheet turnback!
    c.vline(23, 9, 18, whi[5])
    c.hline(24, 38, 11, gls[6])                   # sunlit blanket fold

    # Crisp 1px Front Mattress Edge (y=19) & Motorized Bed Frame Skirt with Blue Mana-Strip (y=20..23)
    c.hline(8, 39, 19, whi[6])
    c.rect(8, 20, 39, 22, cwh[4])
    c.hline(10, 37, 21, gls[6])                   # continuous glowing blue mana-strip along bed rail!
    c.hline(16, 31, 21, tel[5])

    # Molded Clinical White-and-Blue Safety Guardrail Along Front Edge (x=13..34, y=15..20)
    c.rect(13, 15, 34, 17, stl[2])
    c.hline(14, 33, 16, whi[6])                   # top safety rail bar
    for sx in (15, 23, 32):
        c.vline(sx, 17, 20, cwh[4])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w01-med-ivp (1x3 = 16x48, Class A)
# Chrome medical IV stand hanging a glowing teal healing-elixir bag.
# ---------------------------------------------------------------------------
def make_med_ivp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow under 5-star rolling IV base
    c.ellipse(8.5, 44.0, 6.0, 2.2, asp[0])

    # --- 1) 5-Wheel Chrome Star Base at Bottom (x=2..13, y=40..45) ---
    c.hline(3, 12, 42, kur[0])
    c.hline(3, 12, 41, whi[6])
    c.hline(5, 10, 40, ibu[5])
    # 3 visible medical casters (left, center-front, right)
    for wx, wy in ((2, 43), (7, 44), (12, 43)):
        c.rect(wx, wy, wx + 1, wy + 1, kur[2])
        c.px(wx, wy, cwh[5])

    # --- 2) Slender Gleaming Chrome Telescoping Pole + Digital Infusion Pump (y=4..41) ---
    c.vline(7, 5, 41, whi[6])
    c.vline(8, 5, 41, stl[3])
    # Digital Smart Mana-Infusion Pump Box clamped mid-pole (x=5..10, y=22..27)
    c.rect(5, 22, 10, 27, stl[1])
    c.rect(6, 23, 9, 26, cwh[5])
    c.hline(7, 8, 24, tel[5])                     # glowing teal drip-rate screen
    c.px(7, 25, whi[6])

    # Dual Curved Chrome Ram's-Horn IV Hooks at Top (x=3..12, y=3..6)
    c.hline(3, 12, 4, whi[6])
    c.px(3, 5, ibu[6])
    c.px(12, 5, ibu[6])
    c.px(7, 3, whi[6])

    # --- 3) Glowing Teal Healing-Elixir IV Bag (Left Hook, x=2..6, y=6..16) + Ruby Vial (Right) ---
    # Primary Glowing Teal Elixir Bag
    c.rect(2, 7, 6, 15, tel[2])
    c.rect(3, 8, 5, 14, tel[5])                   # luminous teal healing potion!
    c.vline(3, 8, 12, whi[6])                     # crisp bag highlight
    c.hline(3, 5, 9, gls[6])                      # fluid level meniscus
    c.px(4, 6, cwh[5])                            # hanger loop
    c.vline(4, 16, 23, gls[5])                    # IV drip tube feeding into smart pump!

    # Secondary Compact Sapphire/Ruby Booster Bottle on Right Hook (x=10..13, y=7..13)
    c.rect(10, 8, 13, 13, red[2])
    c.rect(11, 9, 12, 12, red[4])
    c.px(11, 9, whi[6])
    c.px(11, 7, cwh[5])
    c.line(11, 14, 9, 22, gls[4])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w01-med-mon (2x3 = 32x48, Class A)
# Wheeled medical cart with crisp ECG and mana-wave dual screen.
# ---------------------------------------------------------------------------
def make_med_mon() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]
    org = R["orange"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(5, 43, 28, 45, asp[0])

    # --- 1) Rolling Clinical Cart Base, Casters & Medical Supply Drawers (x=5..26, y=23..45) ---
    for wx in (6, 23):
        c.rect(wx, 42, wx + 2, 44, kur[2])
        c.px(wx, 42, whi[6])

    c.rect(5, 22, 26, 42, stl[1])
    # 5px deep 3/4 Cart Worktop & Sensor Keyboard Tray (y=22..26)
    c.rect(6, 22, 25, 25, whi[5])
    c.hline(6, 25, 22, cwh[3])
    c.rect(8, 23, 19, 24, cwh[3])                 # wipe-clean clinical keyboard
    c.rect(21, 23, 23, 24, tel[5])                # pulse-ox / mana clip dock
    c.hline(6, 25, 26, whi[6])                    # crisp 1px front tray lip
    c.hline(6, 25, 27, stl[3])

    # Front Cart Column & 2 Sterile White Supply Drawers (y=28..41)
    c.rect(6, 28, 25, 41, cwh[4])
    c.vline(6, 28, 41, whi[6])
    # Drawer 1 & Drawer 2
    for dy in (29, 35):
        c.rect(8, dy, 23, dy + 4, whi[5])
        c.frame(8, dy, 23, dy + 4, cwh[2])
        c.hline(13, 18, dy + 2, tel[4])           # teal drawer pull
    # Coiled ECG / Mana sensor leads hanging on right side hook (x=26..28, y=26..35)
    c.vline(27, 26, 34, gls[5])
    c.px(26, 26, ibu[5])
    c.px(27, 35, tel[5])

    # --- 2) Dual-Screen ECG & Mana-Wave Monitor Head + 4px 3/4 Top Housing (x=5..26, y=3..20) ---
    # Articulated chrome neck connecting cart to monitor (x=14..17, y=19..23)
    c.rect(14, 19, 17, 23, ibu[5])
    c.vline(15, 19, 23, whi[6])

    c.chamfer_rect(5, 3, 26, 19, 1, stl[1])
    # 4px deep 3/4 Clinical White Monitor Top Cap (y=4..7)
    c.rect(6, 4, 25, 6, whi[5])
    c.hline(7, 24, 4, cwh[3])
    c.hline(13, 18, 5, fol[5])                    # top green normal-vitals beacon!
    c.hline(6, 25, 7, whi[6])                     # crisp 1px front bezel lip

    # High-Contrast Clinical Dual Waveform Display (x=7..24, y=8..18)
    c.rect(7, 8, 24, 18, ink[0])
    # Upper Trace: Crisp Emerald-Green ECG Heartbeat Spike (y=9..12)
    c.hline(8, 12, 11, fol[5])
    c.px(13, 10, fol[6])
    c.vline(14, 9, 12, whi[6])                    # sharp QRS heartbeat peak!
    c.px(15, 12, fol[5])
    c.hline(16, 20, 11, fol[5])
    c.rect(22, 9, 23, 10, fol[6])                 # BPM numeric readout

    c.hline(8, 23, 13, kur[2])                    # split-screen divider

    # Lower Trace: Smooth Luminous Cyan Mana-Circuit Sine Wave (y=14..17)
    mana_y = [16, 15, 14, 15, 16, 17, 16, 15, 14, 15, 16]
    for idx, my in enumerate(mana_y):
        c.px(8 + idx, my, gls[6] if my == 14 else tel[5])
    c.rect(21, 15, 23, 16, gls[6])                # MP% numeric readout

    return c


# ---------------------------------------------------------------------------
# 5. hg-w01-med-cab (3x3 = 48x48, Class A)
# Glass-front sterile cabinet stocked with rows of red and blue vials.
# ---------------------------------------------------------------------------
def make_med_cab() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 44, 45, asp[0])
    c.hline(7, 43, 46, asp[1])

    # --- 1) Sterile Clinical-White Apothecary Cabinet Body (x=4..43, y=2..44) ---
    c.rect(4, 2, 43, 44, stl[1])

    # 6px deep 3/4 Clean White Cabinet Top Plane (y=3..8)
    c.rect(5, 3, 42, 8, cwh[5])
    c.hline(5, 42, 3, cwh[3])
    c.vline(5, 3, 8, whi[6])
    # First-aid hardcase resting neatly on top-right of cabinet roof for extra 3/4 depth
    c.rect(28, 4, 38, 7, whi[6])
    c.hline(32, 34, 5, red[4])
    c.hline(5, 42, 9, whi[6])                     # crisp 1px front roof lip
    c.hline(5, 42, 10, cwh[2])                    # subtle clinical eave shadow

    # White Header Band with Teal Healer Cross Emblem (y=11..13)
    c.rect(5, 11, 42, 13, whi[5])
    c.hline(22, 25, 12, tel[4])
    c.vline(23, 11, 13, tel[4])
    c.vline(24, 11, 13, tel[4])

    # --- 2) Twin Sterile Glass Doors Revealing Rows of Red & Blue Healing Vials (x=7..40, y=14..32) ---
    c.rect(5, 14, 6, 33, whi[5])
    c.rect(41, 14, 42, 33, cwh[3])
    c.rect(7, 14, 40, 32, gls[2])
    c.hline(8, 39, 14, whi[6])                    # bright sterile interior LED strip

    # Shelf 1 (y=15..22, shelf at y=23): Ruby Health Elixirs (left) & Sapphire Mana Potions (right)
    for vx in (9, 13, 17, 20):
        c.rect(vx, 18, vx + 2, 22, red[4])        # ruby health potion bottle
        c.px(vx, 18, whi[6])
        c.px(vx + 1, 17, cwh[5])                  # sterile silver stopper
    for vx in (26, 30, 34, 37):
        c.rect(vx, 18, vx + 2, 22, blu[4])        # sapphire mana recovery vial
        c.px(vx, 18, gls[6])
        c.px(vx + 1, 17, whi[6])
    c.hline(7, 40, 23, cwh[5])                    # stainless middle shelf

    # Shelf 2 (y=24..31): Teal High-Grade Antidotes & White Sterile Bandage Packs
    for vx in (9, 13, 17):
        c.rect(vx, 27, vx + 2, 31, tel[5])        # glowing teal regeneration elixir
        c.px(vx, 27, whi[6])
        c.px(vx + 1, 26, whi[6])
    # Sterile medkit boxes on lower-right shelf
    c.rect(26, 27, 32, 31, whi[6])
    c.hline(28, 30, 29, red[4])
    c.rect(34, 28, 38, 31, cwh[5])
    c.hline(35, 37, 29, gls[5])

    # Center double-glass door mullion & chrome locks
    c.vline(23, 14, 32, whi[5])
    c.vline(24, 14, 32, cwh[3])
    c.line(10, 20, 13, 17, whi[6])                # glass door specular reflection

    # --- 3) Lower Locked White Narcotics/Elixir Drawers (y=33..43) ---
    c.hline(5, 42, 33, whi[6])
    c.rect(5, 34, 42, 42, cwh[4])
    c.rect(7, 35, 22, 41, whi[5])                 # left lower cabinet door
    c.rect(25, 35, 40, 41, whi[5])                # right lower cabinet door
    c.px(20, 38, tel[5])                          # smart badge locks
    c.px(27, 38, tel[5])
    c.hline(5, 42, 43, ibu[5])                    # stainless base kickplate

    return c


# ---------------------------------------------------------------------------
# 6. hg-w01-med-scr (3x3 = 48x48, Class A)
# Clean white-and-blue translucent medical privacy screen on casters.
# 3 hinged panels arranged in a 3/4 zig-zag fold for genuine physical depth!
# ---------------------------------------------------------------------------
def make_med_scr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]

    # Three panels staggered in 3/4 zig-zag depth:
    # Panel 1 (Left, forward: x=4..17, y=6..40), Panel 2 (Center, recessed: x=17..30, y=4..38),
    # Panel 3 (Right, forward: x=30..43, y=6..40)
    panels = [
        (4, 17, 6, 40, True),
        (17, 30, 4, 38, False),
        (30, 43, 6, 40, True),
    ]

    # Ground shadows & swivel caster feet under each panel joint
    for fx, fy in ((5, 42), (17, 40), (30, 40), (41, 42)):
        c.rect(fx, fy + 2, fx + 3, fy + 3, asp[0])
        c.hline(fx - 1, fx + 2, fy, ibu[5])       # stabilizer outrigger bar
        c.rect(fx, fy + 1, fx + 1, fy + 2, stl[2])
        c.px(fx, fy + 1, whi[6])

    for px0, px1, py0, py1, is_fwd in panels:
        # Clean White Powder-Coated Frame + 3px 3/4 Top Frame Rail
        c.rect(px0, py0, px1, py1, stl[2])
        c.rect(px0 + 1, py0 + 1, px1 - 1, py0 + 2, whi[6] if is_fwd else cwh[4])
        c.vline(px0 + 1, py0 + 1, py1 - 1, whi[6] if is_fwd else cwh[4])
        c.vline(px1 - 1, py0 + 1, py1 - 1, cwh[3])
        c.hline(px0 + 1, px1 - 1, py1 - 1, cwh[4])

        # Translucent-Look Pale Cyan-Blue Pleated Clinical Curtain Fabric (x=px0+2..px1-2, y=py0+3..py1-2)
        fx0, fx1 = px0 + 2, px1 - 2
        fy0, fy1 = py0 + 3, py1 - 2
        base_c = gls[6] if is_fwd else gls[5]
        fold_c = whi[5] if is_fwd else gls[6]
        shad_c = gls[5] if is_fwd else gls[4]
        c.rect(fx0, fy0, fx1, fy1, base_c)
        # Vertical soft pleat folds
        for vx in range(fx0 + 1, fx1, 3):
            c.vline(vx, fy0, fy1, fold_c)
            if vx + 1 <= fx1:
                c.vline(vx + 1, fy0, fy1, shad_c)
        # Calming clinical teal-blue horizontal accent band across upper-mid curtain
        c.hline(fx0, fx1, py0 + 9, tel[5] if is_fwd else tel[4])
        c.hline(fx0, fx1, py0 + 10, gls[4])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w01-med-str (3x2 = 48x32, Class B)
# Modern red-and-silver paramedic stretcher with safety straps.
# ---------------------------------------------------------------------------
def make_med_str() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow under roll-in ambulance stretcher
    c.rect(5, 28, 44, 30, asp[0])

    # --- 1) Collapsible Silver Aluminum X-Frame Undercarriage & 4 Casters (y=17..29) ---
    # Lower horizontal chassis runner rail (x=7..40, y=25..26)
    c.hline(7, 40, 25, whi[6])
    c.hline(7, 40, 26, stl[3])
    # Scissor X-frame tubular aluminum struts!
    c.line(11, 18, 36, 25, ibu[5])
    c.line(11, 19, 36, 26, stl[3])
    c.line(11, 25, 36, 18, whi[6])
    c.line(11, 26, 36, 19, stl[4])
    c.rect(22, 21, 25, 22, org[5])                # central orange hydraulic release pivot!

    # 4 Paramedic Locking Casters (rear pair y=24..26, front pair y=26..29)
    for wx, wy in ((9, 25), (37, 25), (7, 26), (39, 26)):
        c.rect(wx, wy, wx + 2, wy + 2, kur[1])
        c.px(wx + 1, wy, whi[6])
        c.px(wx, wy + 1, red[4])                  # red wheel brake pedal

    # --- 2) High-Vis Crimson Paramedic Cushion + Silver Tubular Guard Frame (x=3..44, y=6..18) ---
    # Push/pull silver tubular grab handles at head (x=2..4) and foot (x=43..45)
    c.rect(2, 10, 4, 15, stl[1])
    c.vline(3, 11, 14, whi[6])
    c.rect(43, 11, 45, 16, stl[1])
    c.vline(44, 12, 15, ibu[6])

    # Main 9px Deep 3/4 Padded Trauma Mattress (x=4..43, y=7..17)
    c.chamfer_rect(4, 7, 43, 18, 1, kur[0])
    # Inclined raised head-section on left (x=5..15, y=6..15)
    c.rect(5, 6, 15, 15, red[4])
    c.rect(6, 7, 12, 14, whi[6])                  # wipe-clean white vinyl trauma pillow
    c.hline(5, 15, 6, red[5])
    # Flat crimson padded body mattress (x=16..42, y=8..15)
    c.rect(16, 8, 42, 15, red[3])
    c.hline(16, 42, 9, red[4])

    # Two Heavy Black/Orange Quick-Release Safety Restraint Straps Across Mattress! (x=20..22, x=32..34)
    for sx in (20, 32):
        c.rect(sx, 8, sx + 2, 17, kur[1])
        c.rect(sx, 11, sx + 2, 12, whi[6])        # quick-release chrome buckle
        c.px(sx + 1, 11, org[5])                  # orange release button

    # Crisp 1px Brushed-Aluminum Perimeter Frame Rail Along Front (y=16..17)
    c.hline(5, 42, 16, whi[6])
    c.hline(5, 42, 17, ibu[5])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w01-med-dsk (4x2 = 64x32, Class B)
# Clean white curved nurse desk with glowing medical monitor and trays.
# ---------------------------------------------------------------------------
def make_med_dsk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]
    red = R["red"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.chamfer_rect(4, 29, 61, 30, 3, asp[0])
    c.hline(7, 59, 31, asp[1])

    # --- 1) Curved Porcelain-White Clinical Nurse & Healer Station Body (x=2..61, y=8..29) ---
    c.chamfer_rect(2, 8, 61, 29, 3, stl[1])

    # 8px deep 3/4 Sterile White Corian Counter Top (y=9..16)
    c.chamfer_rect(3, 9, 60, 16, 2, whi[5])
    c.hline(5, 58, 9, cwh[3])
    c.vline(3, 10, 16, whi[6])
    # Raised patient chart transaction shelf along front/outer arc
    c.hline(8, 55, 15, whi[6])

    # Countertop Clinical Props:
    # Left: Stainless Surgical/Elixir Kidney Tray + 3 Potion Vials (x=7..18, y=10..14)
    c.rect(7, 11, 17, 14, cwh[3])
    c.rect(8, 12, 16, 13, ibu[6])
    c.rect(9, 10, 10, 12, red[4])                 # red vial
    c.rect(12, 10, 13, 12, tel[5])                # teal elixir vial
    c.rect(15, 10, 16, 12, gls[6])                # cyan mana vial

    # Center: Slim Glowing Clinical Ward Monitor on Chrome Stand (Class B: 1-2px slim bezel! x=24..39, y=2..12)
    c.rect(30, 11, 33, 14, ibu[5])
    c.rect(24, 2, 39, 10, stl[1])
    c.hline(25, 38, 2, whi[6])
    c.rect(25, 3, 38, 9, ink[0])
    # 4-bed ward vital & mana-regen grid on monitor
    c.hline(26, 31, 4, fol[5])
    c.hline(33, 37, 4, tel[5])
    c.hline(26, 31, 7, gls[6])
    c.hline(33, 37, 7, whi[6])

    # Right: Stacked Medical Clipboards & Sanitizer Pump Bottle (x=45..56, y=9..14)
    c.rect(45, 11, 51, 14, gls[5])                # blue chart clipboard
    c.rect(46, 11, 50, 13, whi[6])
    c.rect(54, 9, 56, 13, whi[6])                 # sanitizer dispenser bottle
    c.hline(54, 56, 11, tel[5])
    c.px(55, 8, cwh[4])                           # pump nozzle

    # Crisp 1px Front White Counter Bullnose Edge (y=17) & Subtle Shadow (y=18)
    c.hline(4, 59, 17, whi[6])
    c.hline(3, 60, 18, cwh[2])

    # --- 2) Front Vertical Elevation: Clean White Panels + Teal Healer Cross & LED Strip (y=19..28) ---
    c.rect(3, 19, 60, 27, cwh[5])
    c.rect(3, 19, 10, 27, whi[5])                 # sunlit left curved cheek
    c.vline(3, 19, 27, whi[6])
    c.rect(53, 19, 60, 27, cwh[3])                # shaded right curved cheek

    # Recessed Glowing Teal-Cyan Healing Ward Accent Band Across Front (y=20)
    c.hline(11, 52, 20, tel[5])
    c.hline(22, 41, 20, gls[6])

    # Central Sterile Teal Medical Cross Emblem on Front Panel (x=29..34, y=22..26)
    c.rect(31, 22, 32, 26, tel[4])
    c.rect(29, 23, 34, 25, tel[4])
    c.rect(31, 23, 32, 25, tel[5])

    # Brushed-Stainless Plinth Kickplate (y=28)
    c.hline(4, 59, 28, ibu[5])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w01-med-frz (2x3 = 32x48, Class A)
# Compact stainless medical freezer with digital temp display.
# ---------------------------------------------------------------------------
def make_med_frz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    red = R["red"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.rect(5, 43, 28, 45, asp[0])
    c.hline(7, 26, 46, asp[1])

    # --- 1) Compact Stainless Ultra-Low Cryo Freezer Chassis (x=5..26, y=3..44) ---
    c.rect(5, 3, 26, 44, kur[0])

    # 6px deep 3/4 Brushed-Stainless Top Roof Plane (y=4..9)
    c.rect(6, 4, 25, 8, ibu[5])
    c.hline(6, 25, 4, stl[3])
    c.vline(6, 4, 8, cwh[5])
    # Top compressor vent grille plate
    c.rect(9, 5, 22, 7, stl[4])
    c.hline(6, 25, 9, whi[6])                     # crisp 1px front roof lip
    c.hline(6, 25, 10, stl[2])

    # Upper Digital Cryo-Controller Header ("-80°C") (y=11..15)
    c.rect(6, 11, 25, 15, cwh[4])
    c.rect(9, 12, 19, 14, ink[0])
    c.hline(10, 16, 13, gls[6])                   # glowing icy-blue "-80C" digits!
    c.px(18, 13, tel[5])
    c.px(22, 13, tel[5])                          # cryo lock OK LED
    c.px(23, 13, red[4])

    # --- 2) Heavy Insulated Stainless Cryo Door with Frost-Tinted Elixir Window (y=16..37) ---
    c.hline(6, 25, 16, kur[1])                    # insulated door gasket seam
    c.rect(6, 17, 25, 37, cwh[4])
    c.vline(6, 17, 37, whi[5])
    c.vline(25, 17, 37, stl[3])

    # Vertical Triple-Pane Cryo Viewing Window Glowing Icy Cyan Inside (x=9..18, y=19..34)
    c.rect(9, 19, 18, 34, stl[3])
    c.rect(10, 20, 17, 33, gls[2])
    # Cryo racks of glowing blue/teal serum & S-rank elixir ampoules inside!
    for sy in (22, 26, 30):
        c.hline(10, 17, sy + 2, ibu[5])
        for ax in (11, 13, 15):
            c.vline(ax, sy, sy + 1, gls[6] if sy != 26 else tel[5])
    # Frost rim & glass specular glint
    c.vline(10, 20, 33, whi[6])
    c.px(16, 21, whi[5])

    # Heavy Chrome Compression Lever Latch on Right of Door (x=21..23, y=24..29)
    c.rect(21, 24, 23, 29, stl[2])
    c.vline(22, 24, 29, whi[6])
    c.hline(20, 22, 26, whi[6])

    # --- 3) Lower Compressor Louver Grille & Leveling Feet (y=38..43) ---
    c.rect(6, 38, 25, 43, stl[3])
    for ly in (39, 41):
        c.hline(8, 23, ly, kur[1])
        c.hline(8, 23, ly + 1, ibu[5])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w01-med-til (3x2 = 48x32, Class D, decal=true)
# Clean pale-slate clinical floor tile decal.
# Calm low-contrast walkable floor palette (dL <= 16.5, adj <= 2.4), zero shadow!
# ---------------------------------------------------------------------------
def make_med_til() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    con = R["concrete"]
    cwh = R["coolwhite"]
    gls = R["glass"]

    # Sterile pale-slate welded hospital vinyl floor decal (x=0..47, y=0..31)
    # Using strictly adjacent upper-lightness calm tones: con[4..5] + cwh[2..4] + gls[5] (L=74..91, span ~16.5 dL!)
    c.rect(0, 0, 47, 31, cwh[2])
    c.rect(1, 1, 46, 30, cwh[3])

    # Seamless 16x16 clinical cleanroom floor grid (3x2 slabs)
    for gx in (15, 31):
        c.vline(gx, 1, 30, con[4])
        c.vline(gx + 1, 1, 30, cwh[4])
    c.hline(1, 46, 15, con[4])
    c.hline(1, 46, 16, cwh[4])

    # Calm hospital-ward blue-cyan sanitary guide border & corner cross pips (gls[5] has L~75, matching con[4]!)
    c.frame(3, 3, 44, 28, gls[5])
    for ty in (0, 16):
        for tx in (0, 16, 32):
            # Subtle 2px sterile terrazzo speckle cluster inside each tile
            sx, sy = tx + 7, ty + 7
            if 4 < sx < 43 and 4 < sy < 27:
                c.hline(sx, sx + 1, sy, cwh[4])
                c.px(sx + 3, sy + 2, con[4])

    # Subtle sterile medical cross motif inlaid in center joint (x=22..25, y=14..17)
    c.rect(22, 15, 25, 16, gls[5])
    c.rect(23, 14, 24, 17, gls[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w01-med-pod", 3, 3, "Class A", make_med_pod),
    ("hg-w01-med-bed", 3, 2, "Class B", make_med_bed),
    ("hg-w01-med-ivp", 1, 3, "Class A", make_med_ivp),
    ("hg-w01-med-mon", 2, 3, "Class A", make_med_mon),
    ("hg-w01-med-cab", 3, 3, "Class A", make_med_cab),
    ("hg-w01-med-scr", 3, 3, "Class A", make_med_scr),
    ("hg-w01-med-str", 3, 2, "Class B", make_med_str),
    ("hg-w01-med-dsk", 4, 2, "Class B", make_med_dsk),
    ("hg-w01-med-frz", 2, 3, "Class A", make_med_frz),
    ("hg-w01-med-til", 3, 2, "Class D (decal)", make_med_til),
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
        "HG01 Hunter Association & S-Rank Guild HQ - Batch hg01_b06 Hunter Hospital & Healer Medbay (4x QA | hunter-gate.json)",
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
