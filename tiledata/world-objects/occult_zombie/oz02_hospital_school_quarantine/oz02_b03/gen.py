#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz02_b03.

World: occult_zombie / Wave: oz02_hospital_school_quarantine / Batch: oz02_b03
Title: 질병관리 격리소·방역 텐트·검역 게이트 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult epidemic quarantine RPG top-down
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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


def draw_biohazard_7x7(c: Canvas, cx: int, cy: int, fg: RGBA, core_bg: RGBA) -> None:
    """Crisp 7x7 3-lobe biohazard trefoil emblem centered at (cx, cy)."""
    # Top crescent lobe (horns at y-3, notch open at cx, cy-3)
    c.px(cx - 1, cy - 3, fg)
    c.px(cx + 1, cy - 3, fg)
    c.px(cx - 2, cy - 2, fg)
    c.px(cx - 1, cy - 2, fg)
    c.px(cx + 1, cy - 2, fg)
    c.px(cx + 2, cy - 2, fg)
    c.px(cx, cy - 1, fg)
    # Bottom-left crescent lobe
    c.px(cx - 2, cy, fg)
    c.px(cx - 1, cy + 1, fg)
    c.px(cx - 3, cy + 1, fg)
    c.px(cx - 3, cy + 2, fg)
    c.px(cx - 2, cy + 2, fg)
    c.px(cx - 1, cy + 3, fg)
    # Bottom-right crescent lobe
    c.px(cx + 2, cy, fg)
    c.px(cx + 1, cy + 1, fg)
    c.px(cx + 3, cy + 1, fg)
    c.px(cx + 3, cy + 2, fg)
    c.px(cx + 2, cy + 2, fg)
    c.px(cx + 1, cy + 3, fg)
    # Inner ring & open center eye
    c.px(cx, cy + 1, fg)
    c.px(cx, cy, core_bg)


def draw_biohazard_11x11(c: Canvas, cx: int, cy: int, fg: RGBA, hi: RGBA, bg: RGBA) -> None:
    """Bold 11x11 road-stencil biohazard emblem centered at (cx, cy)."""
    # Outer ring hint
    for dx, dy in [(-2, -1), (2, -1), (0, 2), (-1, -2), (1, -2), (-2, 1), (2, 1)]:
        c.px(cx + dx, cy + dy, fg)
    # Top crescent horns
    for dx, dy in [
        (-2, -5), (2, -5),
        (-3, -4), (-2, -4), (2, -4), (3, -4),
        (-3, -3), (-2, -3), (-1, -3), (1, -3), (2, -3), (3, -3),
        (-1, -2), (0, -2), (1, -2),
    ]:
        c.px(cx + dx, cy + dy, hi if dy <= -4 else fg)
    # Bottom-left crescent horns
    for dx, dy in [
        (-4, 0), (-3, 0),
        (-5, 1), (-4, 1), (-2, 1),
        (-5, 2), (-4, 2), (-3, 2), (-2, 2),
        (-4, 3), (-3, 3), (-2, 3),
        (-2, 4), (-1, 4),
    ]:
        c.px(cx + dx, cy + dy, hi if dx <= -4 else fg)
    # Bottom-right crescent horns
    for dx, dy in [
        (3, 0), (4, 0),
        (2, 1), (4, 1), (5, 1),
        (2, 2), (3, 2), (4, 2), (5, 2),
        (2, 3), (3, 3), (4, 3),
        (1, 4), (2, 4),
    ]:
        c.px(cx + dx, cy + dy, fg)
    # Stencil center punch-outs & 3 radial gap slits
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, bg)
    c.px(cx, cy - 4, bg)
    c.px(cx, cy - 3, bg)
    c.px(cx - 3, cy + 1, bg)
    c.px(cx + 3, cy + 1, bg)


# ---------------------------------------------------------------------------
# 1. oz-w02-qur-tent — 64x48px (4x3, Class A)
# 노란 방역 격리 에어텐트·제독 입구 — Inflatable yellow-and-white epidemic
# quarantine tent marked with crisp biohazard emblems.
# ---------------------------------------------------------------------------
def make_qur_tent() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    yel = R["yellow"]
    aka = R["aka"]
    mpl = R["maple"]
    red = R["red"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]

    # Grounded contact shadow beneath tent footprint & side HEPA blower
    c.ellipse(30.5, 43.0, 28.5, 3.6, ink[0])
    c.rect(5, 41, 55, 45, ink[0])
    c.rect(22, 42, 38, 46, ink[0])
    c.rect(55, 39, 62, 44, ink[0])

    # Corner yellow guy-lines & steel ground stakes
    c.line(2, 42, 6, 33, cha[6])
    c.px(2, 43, stl[4])
    c.px(1, 43, ink[0])
    c.line(56, 33, 59, 36, cha[5])

    # --- Main Tent 3/4 Arched Roof Vault (x=5..55, y=3..24) ---
    for y in range(4, 25):
        # Rounded roof shoulder taper at very top (y=4..7)
        inset = 3 if y == 4 else (2 if y == 5 else (1 if y == 6 else 0))
        x_l = 5 + inset
        x_r = 55 - inset
        c.px(x_l, y, ink[0])
        c.px(x_r, y, ink[0])
        for x in range(x_l + 1, x_r):
            # White/cool-white taut PVC roof fabric shaded top-to-front
            if y <= 8:
                col = wht[6] if x < 34 else wht[5]
            elif y <= 14:
                col = wht[5] if x < 36 else cwh[4]
            elif y <= 19:
                col = cwh[4] if x < 34 else cwh[3]
            else:
                col = cwh[3] if x < 32 else cwh[2]
            # Welded horizontal PVC panel seams
            if y in (10, 17):
                col = cwh[2] if y == 17 else cwh[3]
            c.px(x, y, col)
    c.hline(8, 52, 3, ink[0])

    # Skylight translucent vent strip along upper ridge (x=14..46, y=6..8)
    c.rect(14, 6, 46, 8, gls[3])
    c.hline(15, 45, 7, gls[5])
    c.hline(16, 30, 6, gls[6])

    # Left Roof Bay KDCA Medical Blue Cross + Quarantine Stripe (x=12..18, y=11..17)
    c.rect(12, 11, 18, 17, wht[6])
    c.frame(12, 11, 18, 17, blu[3])
    c.rect(14, 12, 16, 16, red[3])
    c.rect(13, 13, 17, 15, red[3])
    c.px(15, 14, red[4])

    # Right Roof Bay Hazard Yellow Biohazard Roof Plaque (x=42..49, y=10..18)
    c.rect(41, 10, 49, 18, ink[0])
    c.rect(42, 11, 48, 17, cha[7])
    draw_biohazard_7x7(c, 45, 14, ink[0], cha[7])

    # --- Front Vertical Wall Panels (x=6..54, y=24..42) ---
    c.rect(6, 24, 54, 42, ink[0])
    for y in range(24, 41):
        for x in range(7, 54):
            if y < 34:
                col = wht[4] if x < 30 else cwh[3]
            elif y == 34:
                col = kur[1]
            elif y <= 38:
                # Bold hazard yellow lower wall band
                col = cha[6] if x < 30 else cha[5]
            else:
                # Heavy weighted dark PVC water-ballast skirt
                col = kur[2] if (x % 3 != 0) else kur[1]
            c.px(x, y, col)

    # Left Front Bay Observation Window & Warning Placard (x=11..19, y=26..33)
    c.rect(11, 26, 19, 32, ink[0])
    c.rect(12, 27, 18, 31, gls[2])
    c.vline(15, 27, 31, wht[4])
    c.px(13, 28, gls[5])
    c.px(13, 29, tel[4])
    c.px(17, 28, gls[5])
    # Diagonal hazard stripes on lower band left & right
    for x in range(11, 20):
        for y in range(35, 38):
            c.px(x, y, cha[7] if ((x + y) // 2) % 2 == 0 else kur[1])
    for x in range(41, 50):
        for y in range(35, 38):
            c.px(x, y, cha[6] if ((x + y) // 2) % 2 == 0 else kur[1])

    # Right Front Bay Biohazard Sign & Ventilation Intake Port (x=42..49, y=25..33)
    c.rect(42, 25, 49, 33, ink[0])
    c.rect(43, 26, 48, 32, aka[6])
    c.hline(43, 48, 26, cha[7])
    # Mini trefoil on front sign
    c.px(45, 28, ink[0])
    c.px(46, 28, ink[0])
    c.px(44, 30, ink[0])
    c.px(47, 30, ink[0])
    c.px(45, 31, cha[7])

    # --- Four Heavy Pressurized Yellow Inflatable Air-Ribs (protruding 1px) ---
    rib_xs = [(5, 10), (19, 23), (37, 41), (50, 55)]
    for rx0, rx1 in rib_xs:
        top_y = 4 if rx0 in (5, 50) else 3
        c.hline(rx0 + 1, rx1 - 1, top_y - 1, ink[0])
        for y in range(top_y, 43):
            c.px(rx0, y, ink[0])
            c.px(rx1, y, ink[0])
            span = rx1 - rx0 - 1
            for i in range(span):
                px_x = rx0 + 1 + i
                if y >= 40:
                    # Heavy rubberizedrib foot cuff
                    col = kur[2] if i == 0 else kur[1]
                elif y < 23:
                    # Roof arch illumination
                    if i == 0:
                        col = yel[4] if y < 15 else cha[7]
                    elif i == 1:
                        col = cha[7] if y < 18 else cha[6]
                    elif i == span - 1:
                        col = cha[4]
                    else:
                        col = cha[6]
                else:
                    # Vertical column shading
                    if i == 0:
                        col = cha[7]
                    elif i == span - 1:
                        col = cha[4]
                    else:
                        col = cha[6] if y < 33 else cha[5]
                # Rib segmentation weld rings
                if y in (9, 16, 23, 31, 39) and y < 40:
                    col = cha[4] if i > 0 else cha[5]
                c.px(px_x, y, col)
        c.hline(rx0, rx1, 42, ink[0])

    # --- Center Decontamination Airlock Vestibule Entrance (x=21..39, y=18..45) ---
    # Projecting inflatable yellow decon portal collar
    c.rect(21, 18, 39, 43, ink[0])
    # Top arch roof of vestibule (y=18..22)
    c.rect(22, 19, 38, 22, cha[7])
    c.hline(23, 36, 19, yel[4])
    c.hline(22, 38, 22, cha[5])
    # Left & right vestibule air-tubes (x=22..24, x=36..38, y=22..42)
    for y in range(22, 43):
        c.px(22, y, yel[4] if y < 30 else cha[7])
        c.px(23, y, cha[6])
        c.px(24, y, cha[5])
        c.px(36, y, cha[6])
        c.px(37, y, cha[5])
        c.px(38, y, cha[4])
        if y in (28, 35):
            c.hline(22, 24, y, cha[4])
            c.hline(36, 38, y, cha[3])

    # Hazard header banner above doorway (x=25..35, y=22..25)
    c.rect(25, 22, 35, 25, kur[0])
    for x in range(25, 36):
        c.px(x, 23, cha[7] if (x % 2 == 0) else kur[1])
        c.px(x, 24, red[4] if 28 <= x <= 32 else kur[1])

    # Airlock doorway with translucent PVC strip curtains & glowing interior (x=25..35, y=26..41)
    c.rect(25, 26, 35, 41, ink[0])
    # Left & right hanging clear blue vinyl decon strips
    for sx in (26, 27, 28, 32, 33, 34):
        for y in range(26, 41):
            col = gls[4] if (sx in (26, 32) and y < 34) else (gls[3] if y < 37 else gls[2])
            if (sx + y) % 5 == 0:
                col = gls[5]
            c.px(sx, y, col)
    # Center parted opening showing eerie teal decon mist light inside
    c.vline(29, 27, 39, tel[2])
    c.vline(31, 27, 39, gls[1])
    c.vline(30, 28, 36, tel[4])
    c.px(30, 30, tel[5])

    # Yellow gridded decontamination footbath tray at threshold (x=23..37, y=42..45)
    c.rect(23, 42, 37, 45, ink[0])
    c.rect(24, 42, 36, 44, cha[6])
    for gx in range(25, 36, 2):
        c.px(gx, 43, kur[2])
    c.hline(24, 36, 42, yel[4])

    # --- External Portable HEPA Air-Blower Box & Duct Hose (x=54..62, y=32..43) ---
    # Corrugated black air inflation hose entering right wall
    c.rect(53, 36, 57, 39, ink[0])
    for hx in range(53, 57):
        c.vline(hx, 37, 38, kur[3] if hx % 2 == 0 else kur[1])
    # Steel & blue blower unit
    c.rect(56, 32, 62, 42, ink[0])
    c.rect(57, 33, 61, 35, stl[5])  # top plane
    c.hline(57, 60, 33, stl[6])
    c.rect(57, 36, 61, 41, blu[2])  # front face
    c.hline(58, 60, 38, kur[1])     # intake vent slots
    c.hline(58, 60, 40, kur[1])
    c.px(58, 36, grn[4])            # active green power LED
    c.px(60, 36, cha[7])            # pressure gauge dot

    return c


# ---------------------------------------------------------------------------
# 2. oz-w02-qur-gate — 48x48px (3x3, Class A)
# 열화상 체온 측정·소독 분무 게이트 — Walkthrough disinfection misting arch
# wired to a glowing thermal camera display.
# ---------------------------------------------------------------------------
def make_qur_gate() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    yel = R["yellow"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]

    # Grounded shadows for walkthrough arch + wired thermal stanchion
    c.rect(5, 39, 35, 45, ink[0])
    c.ellipse(40.5, 43.0, 5.5, 2.4, ink[0])

    # --- Walkthrough Disinfectant Drainage Ramp Base (x=6..34, y=37..45) ---
    c.rect(6, 37, 34, 45, ink[0])
    # Top rubber floor mat (x=7..33, y=38..42)
    c.rect(7, 38, 33, 42, kur[2])
    # Center stainless drain grate inside archway (x=14..26, y=39..42)
    c.rect(14, 39, 26, 42, stl[2])
    for gx in range(15, 26, 2):
        c.vline(gx, 39, 41, stl[4])
        c.vline(gx + 1, 39, 41, ink[0])
    # Front yellow/black beveled safety ramp lip (y=43..44)
    for x in range(7, 34):
        stripe = ((x) // 2) % 2 == 0
        c.px(x, 43, cha[7] if stripe else kur[1])
        c.px(x, 44, cha[5] if stripe else kur[0])

    # --- Walkthrough Disinfection Arch Structure (x=6..34, y=5..42) ---
    # 3/4 Top Roof Plane (x=6..34, y=5..12)
    c.rect(6, 5, 34, 12, ink[0])
    for y in range(6, 12):
        for x in range(7, 34):
            col = wht[6] if (y <= 7 and x < 26) else (wht[5] if y <= 9 else cwh[4])
            c.px(x, y, col)
    # Recessed top service hatch & blue KDCA roof trim
    c.frame(12, 7, 28, 10, stl[3])
    c.rect(13, 8, 27, 9, cwh[3])
    c.hline(7, 33, 11, blu[3])

    # Roof-mounted status strobe beacon (x=9..12, y=2..6)
    c.rect(9, 2, 12, 6, ink[0])
    c.rect(10, 3, 11, 4, red[4])
    c.px(10, 3, red[5])
    c.hline(10, 11, 5, stl[4])

    # Front Arch Header Fascia (x=6..34, y=12..18)
    c.rect(6, 12, 34, 18, ink[0])
    c.rect(7, 13, 33, 17, wht[4])
    c.hline(7, 33, 13, wht[5])
    c.hline(7, 33, 17, blu[2])
    # Embedded dark digital status display bar on header (x=12..28, y=14..16)
    c.rect(12, 14, 28, 16, kur[0])
    c.px(14, 15, grn[5])  # entry arrow indicator
    c.px(15, 15, grn[4])
    # "36.5" cyan temperature pixels
    for tx in (18, 19, 21, 22, 24, 26):
        c.px(tx, 15, tel[5])
    # Biohazard mini badge on header left (x=8..10, y=14..16)
    c.rect(8, 14, 10, 16, cha[7])
    c.px(9, 15, ink[0])
    # Blue KDCA medical cross on header right (x=30..32, y=14..16)
    c.px(31, 14, blu[3])
    c.hline(30, 32, 15, blu[3])
    c.px(31, 16, blu[3])

    # --- Left Pillar (x=6..13, y=18..42) with 3/4 Inner Wall ---
    c.rect(6, 18, 13, 42, ink[0])
    for y in range(18, 42):
        c.px(7, y, wht[5])   # front left highlight
        c.px(8, y, wht[4])
        c.px(9, y, wht[4])
        c.px(10, y, cwh[3])  # front face right edge
        c.px(11, y, ink[0])  # inner corner seam
        c.px(12, y, stl[3])  # visible 3/4 inner tunnel wall!
    # Wrist sanitizer / IR sensor alcove on left pillar front (x=7..10, y=25..31)
    c.rect(7, 25, 10, 31, kur[1])
    c.rect(8, 26, 9, 29, kur[0])
    c.px(8, 27, tel[5])      # glowing cyan sensor
    c.px(9, 30, grn[4])
    # Lower blue bumper & steel base boot on left pillar
    c.rect(7, 36, 10, 38, blu[2])
    c.rect(7, 39, 10, 41, stl[2])

    # --- Right Pillar (x=27..34, y=18..42) ---
    c.rect(27, 18, 34, 42, ink[0])
    for y in range(18, 42):
        c.px(28, y, stl[2])  # inner tunnel nozzle strip
        c.px(29, y, ink[0])
        c.px(30, y, wht[4])  # front face
        c.px(31, y, cwh[3])
        c.px(32, y, cwh[2])
        c.px(33, y, cwh[1])
    # Warning hazard placard on right pillar front (x=30..32, y=23..29)
    c.rect(30, 23, 32, 29, cha[6])
    c.px(31, 25, ink[0])
    c.px(31, 27, aka[4])
    c.rect(30, 36, 33, 38, blu[2])
    c.rect(30, 39, 33, 41, stl[2])

    # --- Walkthrough Misting Nozzles & Crisp Aerosol Disinfectant Cloud ---
    for ny in (21, 27, 33):
        # Brass/steel misting nozzles on both inner walls
        c.px(12, ny, cha[7])
        c.px(13, ny, stl[6])
        c.px(28, ny, cha[6])
        c.px(27, ny, stl[5])
    # Top ceiling misting nozzle
    c.px(20, 18, stl[6])
    # Fine binary-alpha pixel mist droplets inside open portal (x=14..26, y=19..36)
    mist_pts = [
        (14, 21, gls[6]), (15, 22, tel[5]), (16, 20, gls[5]), (17, 23, gls[4]),
        (26, 21, gls[6]), (25, 22, tel[5]), (24, 20, gls[5]), (23, 23, gls[4]),
        (19, 19, gls[6]), (21, 20, tel[5]), (20, 22, gls[4]),
        (14, 27, gls[6]), (15, 26, gls[5]), (16, 28, tel[4]), (18, 27, gls[4]),
        (26, 27, gls[6]), (25, 28, gls[5]), (23, 26, tel[4]), (21, 28, gls[3]),
        (14, 33, gls[6]), (15, 34, tel[5]), (17, 32, gls[4]),
        (26, 33, gls[6]), (24, 34, tel[5]), (22, 33, gls[4]), (19, 35, gls[3]),
    ]
    for mx, my, mcol in mist_pts:
        c.px(mx, my, mcol)

    # --- Wired Thermal Camera Display Stanchion on Right (x=35..46, y=13..44) ---
    # Armored umbilical power/data cable from right arch foot to stanchion
    c.hline(34, 38, 41, ink[0])
    c.hline(34, 38, 40, kur[2])
    c.px(36, 40, cha[6])  # cable caution tag

    # Heavy round steel stanchion base (x=37..45, y=40..44)
    c.ellipse(41.0, 42.0, 4.2, 2.0, ink[0])
    c.ellipse(41.0, 41.8, 3.2, 1.3, stl[4])
    c.px(40, 41, stl[5])

    # Chrome vertical stand pole (x=40..42, y=28..41)
    for y in range(28, 42):
        c.px(40, y, ink[0])
        c.px(41, y, stl[5] if y % 4 != 0 else stl[3])
        c.px(42, y, ink[0])

    # Thermal Imaging Monitor Tablet (x=36..46, y=17..28)
    c.rect(36, 17, 46, 28, ink[0])
    c.frame(37, 18, 45, 27, kur[2])
    c.hline(37, 45, 18, stl[4])  # top bevel
    # Glowing false-color IR thermal screen (x=38..44, y=19..25)
    c.rect(38, 19, 44, 25, blu[0])
    c.rect(39, 20, 43, 25, blu[1])
    # Thermal head-and-shoulders heat map silhouette!
    c.rect(40, 20, 42, 22, cha[7])  # warm head aura
    c.px(41, 21, red[4])            # hot forehead core
    c.px(41, 20, aka[6])
    c.hline(39, 43, 23, tel[4])     # shoulders aura
    c.hline(40, 42, 23, aka[5])
    c.hline(39, 43, 24, blu[3])
    c.hline(40, 42, 24, cha[6])
    # Bottom screen status bar: green PASS badge
    c.hline(38, 44, 26, kur[1])
    c.px(39, 26, grn[5])
    c.px(40, 26, grn[4])
    c.px(43, 26, tel[5])

    # Dual-lens IR Thermal Camera Pod atop Monitor (x=38..44, y=13..17)
    c.rect(38, 13, 44, 17, ink[0])
    c.hline(39, 43, 14, stl[5])  # top plane of camera pod
    c.rect(39, 15, 43, 16, kur[2])
    c.px(40, 15, gls[5])         # optical lens
    c.px(42, 15, aka[6])         # germanium IR thermal lens
    c.px(41, 14, grn[5])         # active scan LED

    return c


# ---------------------------------------------------------------------------
# 3. oz-w02-qur-desk — 48x32px (3x2, Class A)
# 방역 검역관 아크릴 차단막 접수 테이블 — Folding field triage desk with
# plexiglass shield, swab kits, and clipboard.
# ---------------------------------------------------------------------------
def make_qur_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    wod = R["wood"]
    ced = R["cedar"]

    # Ground contact shadow
    c.rect(4, 26, 43, 30, ink[0])
    c.ellipse(23.5, 28.0, 20.5, 2.2, ink[0])

    # Folding steel table legs visible at left & right corners (y=19..29)
    for lx in (5, 41):
        c.rect(lx, 19, lx + 2, 29, ink[0])
        c.vline(lx + 1, 19, 27, stl[4])
        c.px(lx + 1, 28, kur[1])  # rubber foot

    # --- Blue KDCA Quarantine Front Vinyl Table Skirt (x=7..40, y=19..27) ---
    c.rect(7, 19, 40, 27, ink[0])
    for y in range(19, 27):
        for x in range(8, 40):
            fold = (x % 6 == 0)
            if y == 19:
                col = blu[1]
            elif y <= 24:
                col = blu[2] if fold else blu[3]
            else:
                col = blu[1] if fold else blu[2]
            c.px(x, y, col)
    # White & yellow quarantine cross emblem banner printed on front blue skirt (x=18..29, y=20..25)
    c.rect(18, 20, 29, 25, blu[1])
    c.frame(18, 20, 29, 25, wht[5])
    # Medical cross on left of banner
    c.px(21, 21, wht[6])
    c.hline(20, 22, 22, wht[6])
    c.px(21, 23, wht[6])
    # Yellow text lines ("검역 접수")
    c.hline(24, 27, 22, cha[7])
    c.hline(24, 26, 23, wht[4])

    # --- 3/4 Molded White Folding Tabletop (x=3..44, y=9..19) ---
    c.rect(3, 9, 44, 19, ink[0])
    for y in range(10, 18):
        for x in range(4, 44):
            col = wht[5] if (y <= 12 and x < 34) else (wht[4] if y <= 15 else cwh[3])
            if x == 23:  # center folding table seam
                col = cwh[2]
            c.px(x, y, col)
    c.hline(4, 43, 10, wht[6])  # crisp top-left highlight edge
    c.vline(4, 10, 17, wht[6])
    c.hline(4, 43, 18, stl[3])  # 1px molded steel table lip

    # --- Staff-Side Props Behind Acrylic Shield (y=5..13) ---
    # 1) Open PCR Nasal Swab Kit Box (x=6..14, y=6..12)
    c.rect(6, 6, 14, 12, ink[0])
    c.rect(7, 7, 13, 9, wht[6])    # upright sterile swab sticks/packets
    c.px(8, 7, blu[4])
    c.px(10, 7, tel[4])
    c.px(12, 7, blu[4])
    c.rect(7, 10, 13, 11, blu[3])  # blue box front
    c.px(10, 10, wht[6])

    # 2) Pump Hand Sanitizer Bottle (x=15..18, y=5..12)
    c.rect(15, 7, 18, 12, ink[0])
    c.rect(16, 8, 17, 11, tel[4])
    c.px(16, 8, gls[6])
    c.px(16, 6, wht[6])            # pump neck
    c.hline(16, 18, 5, wht[5])     # pump spout

    # 3) Specimen Tube Rack & Biohazard Waste Cup on Right (x=33..41, y=6..12)
    c.rect(33, 8, 37, 12, ink[0])
    c.rect(34, 9, 36, 11, blu[2])
    c.px(34, 8, red[4])            # red-cap viral transport tube
    c.px(35, 8, cha[7])            # yellow-cap tube
    c.px(36, 8, red[4])
    # Mini orange biohazard sharps cup (x=38..42, y=6..12)
    c.rect(38, 6, 42, 12, ink[0])
    c.hline(39, 41, 7, cha[7])     # yellow snap lid
    c.rect(39, 8, 41, 11, aka[5])
    c.px(40, 9, ink[0])

    # --- Upright Clear Plexiglass / Acrylic Sneeze-Guard Shield (x=8..39, y=2..15) ---
    # Side aluminum mounting clamps on tabletop (x=8..10, x=37..39, y=13..15)
    c.rect(8, 13, 10, 15, ink[0])
    c.px(9, 14, stl[4])
    c.rect(37, 13, 39, 15, ink[0])
    c.px(38, 14, stl[4])

    # Acrylic panel border & semi-transparent tinted glass effect
    c.hline(9, 38, 2, gls[4])
    c.vline(8, 3, 13, gls[4])
    c.vline(39, 3, 13, gls[3])
    # Tint upper background & tabletop seen through acrylic (y=3..13, x=9..38)
    for y in range(3, 14):
        for x in range(9, 39):
            # Bottom center document pass-through cutout (x=19..28, y=11..13) stays open!
            if 19 <= x <= 28 and y >= 11:
                continue
            if c.get_alpha(x, y) == 0:
                c.px(x, y, gls[3] if y <= 8 else gls[4])
            # Specular diagonal glass glare streaks
            if (x + y) in (18, 19, 31):
                c.px(x, y, gls[6] if (x + y) != 19 else wht[6])

    # Crisp acrylic frame highlights & pass-through slot arch
    c.hline(9, 38, 3, gls[6])
    c.hline(9, 18, 13, gls[5])
    c.hline(29, 38, 13, gls[5])
    c.hline(19, 28, 11, gls[6])
    c.vline(19, 11, 13, gls[5])
    c.vline(28, 11, 13, gls[5])

    # Small yellow quarantine warning sticker affixed to upper-left corner of plexiglass
    c.rect(10, 4, 13, 6, cha[7])
    c.px(11, 5, red[3])
    c.px(12, 5, ink[0])

    # --- Patient-Side Props in Front of Shield (y=12..17) ---
    # Wooden Triage Clipboard sliding through pass-through slot (x=20..27, y=12..17)
    c.rect(20, 12, 27, 17, ink[0])
    c.rect(21, 13, 26, 16, ced[3])
    c.hline(22, 25, 13, stl[5])    # metal clipboard clip
    c.rect(22, 14, 25, 16, wht[6]) # white patient questionnaire sheet
    c.px(23, 15, kur[3])
    c.px(24, 15, red[3])
    # Blue ballpoint pen beside clipboard (x=29..32, y=15..16)
    c.line(29, 16, 31, 14, blu[3])
    c.px(32, 14, wht[5])

    # Yellow floor-direction / social-distance desk sticker on front-left corner (x=11..16, y=15..17)
    c.rect(11, 15, 16, 16, cha[7])
    c.px(12, 15, kur[1])
    c.px(14, 15, kur[1])
    c.px(16, 15, kur[1])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w02-qur-cots — 48x32px (3x2, Class A)
# 격리소 접이식 야전 침대 2개·담요 — Pair of olive-green folding aluminum
# quarantine cots with grey emergency blankets.
# ---------------------------------------------------------------------------
def make_qur_cots() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    pav = R["pavement"]
    wht = R["white"]
    cwh = R["coolwhite"]
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    red = R["red"]
    blu = R["blue"]

    def draw_cot_base(x0: int, x1: int) -> None:
        # Ground contact shadows under cot & scissor legs
        c.rect(x0, 25, x1, 29, ink[0])
        # Front & middle aluminum X-frame folding legs (y=22..29)
        c.line(x0 + 2, 22, x0 + 6, 28, stl[4])
        c.line(x0 + 6, 22, x0 + 2, 28, stl[5])
        c.line(x1 - 6, 22, x1 - 2, 28, stl[4])
        c.line(x1 - 2, 22, x1 - 6, 28, stl[5])
        # Center support leg bar
        mid_x = (x0 + x1) // 2
        c.vline(mid_x, 23, 27, stl[3])
        # Dark rubber feet caps
        for fx in (x0 + 2, x0 + 6, mid_x, x1 - 6, x1 - 2):
            c.px(fx, 28, kur[1])
            c.px(fx, 29, ink[0])

        # Main 3/4 Cot Frame & Olive-Green Canvas Deck (y=3..23)
        c.rect(x0, 3, x1, 23, ink[0])
        # Top head aluminum spreader bar (y=4)
        c.hline(x0 + 1, x1 - 1, 4, stl[5])
        c.px(x0 + 1, 4, kur[2])
        c.px(x1 - 1, 4, kur[2])
        # Olive-green taut canvas sleeping deck (y=5..20)
        for y in range(5, 21):
            # Brushed aluminum side rails peeking through canvas sleeves
            c.px(x0 + 1, y, stl[5] if y % 5 == 0 else mid[4])
            c.px(x1 - 1, y, stl[3] if y % 5 == 0 else mid[2])
            for x in range(x0 + 2, x1 - 1):
                # Subtle concave hammock shading toward center
                dist_edge = min(x - (x0 + 2), (x1 - 2) - x)
                if dist_edge == 0:
                    col = mid[5] if x < mid_x else mid[3]
                elif dist_edge <= 2:
                    col = mid[4]
                else:
                    col = mid[3] if (x + y) % 7 != 0 else mos[2]
                c.px(x, y, col)
        # Front aluminum foot spreader bar & front canvas apron (y=21..22)
        c.hline(x0 + 1, x1 - 1, 21, stl[5])
        c.px(x0 + 1, 21, kur[2])
        c.px(x1 - 1, 21, kur[2])
        c.hline(x0 + 2, x1 - 2, 22, mid[2])

        # Disposable white/coolwhite quarantine pillow at head (y=5..9)
        c.rect(x0 + 3, 5, x1 - 3, 9, ink[0])
        c.rect(x0 + 4, 5, x1 - 4, 8, wht[5])
        c.hline(x0 + 5, x1 - 5, 6, wht[6])
        c.hline(x0 + 4, x1 - 4, 8, cwh[3])

    # Draw Left Cot (x=2..20) and Right Cot (x=27..45)
    draw_cot_base(2, 20)
    draw_cot_base(27, 45)

    # --- Left Cot Details: Neatly Folded Grey Relief Blanket + Triage Tag ---
    c.rect(3, 11, 19, 23, ink[0])
    for y in range(12, 22):
        for x in range(4, 19):
            col = con[4] if (y <= 14 and x < 15) else (con[3] if y <= 19 else con[2])
            if y in (15, 17):
                # Red/white Korean disaster relief wool stripe
                col = red[3] if y == 16 else (red[2] if x > 14 else red[3])
            c.px(x, y, col)
    c.hline(4, 18, 15, wht[4])
    c.hline(4, 18, 16, red[3])
    c.hline(4, 18, 12, con[5])  # top folded blanket crease highlight
    # Front drape overhanging foot bar (y=22)
    c.hline(4, 18, 22, con[1])
    # Yellow triage patient tag clipped to front-left corner
    c.rect(3, 21, 5, 24, ink[0])
    c.rect(4, 21, 4, 23, cha[7])

    # --- Right Cot Details: Rumpled/Turned-Back Grey Blanket (Lived-In Ward Feel) ---
    c.rect(28, 11, 44, 22, ink[0])
    for y in range(12, 22):
        for x in range(29, 44):
            # Top-left diagonal fold turned back revealing olive cot canvas
            if (x - 29) + (y - 12) < 5:
                col = mid[3]
            elif (x - 29) + (y - 12) in (5, 6):
                col = pav[5]  # bright underside fold lapel of wool blanket!
            else:
                ripple = ((x + y * 2) % 5 == 0)
                col = pav[2] if ripple else (pav[3] if x < 39 else pav[2])
            c.px(x, y, col)
    # Red relief stripe on rumpled right blanket
    c.hline(31, 43, 18, red[3])
    c.hline(32, 43, 19, wht[3])
    # White medical face mask resting near pillow on right cot
    c.rect(31, 9, 34, 10, cwh[5])
    c.px(30, 9, wht[4])

    # --- Center Ward Gap Prop: Blue Quarantine Bedside Supply Bin & Slippers (x=21..26, y=18..27) ---
    c.rect(21, 19, 26, 26, ink[0])
    c.hline(22, 25, 20, wht[5])   # white snap lid
    c.rect(22, 21, 25, 25, blu[3])
    c.px(23, 23, cha[7])          # tiny biohazard/ward sticker

    return c


# ---------------------------------------------------------------------------
# 5. oz-w02-qur-lab — 48x32px (3x2, Class A)
# 이동식 PCR 바이러스 분석기·냉동고 — Field bio-lab table holding glowing
# sample centrifuge and ultra-cold vaccine chest.
# ---------------------------------------------------------------------------
def make_qur_lab() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]

    # Ground contact shadow across bench + ultra-cold freezer chest
    c.rect(2, 26, 45, 30, ink[0])

    # =========================================================================
    # LEFT: Stainless Steel Mobile Bio-Lab Table (x=2..30, y=10..29)
    # =========================================================================
    # Tubular legs & caster wheels (y=19..29)
    for lx in (3, 28):
        c.rect(lx, 19, lx + 1, 29, ink[0])
        c.vline(lx, 19, 27, stl[4])
        c.px(lx, 28, kur[2])
    # Lower steel reagent shelf (x=4..28, y=22..26)
    c.rect(4, 22, 28, 26, ink[0])
    c.hline(4, 27, 23, stl[4])
    c.hline(4, 27, 24, stl[2])
    # Reagent boxes & yellow sharps box on lower shelf (y=19..24)
    c.rect(6, 20, 12, 24, ink[0])
    c.rect(7, 20, 11, 23, wht[4])
    c.hline(7, 11, 21, blu[3])
    # Yellow biohazard sharps container under table (x=15..20, y=19..24)
    c.rect(15, 19, 20, 24, ink[0])
    c.hline(16, 19, 20, red[3])
    c.rect(16, 21, 19, 23, cha[6])
    c.px(17, 22, ink[0])

    # Brushed stainless steel tabletop (x=2..30, y=10..19)
    c.rect(2, 10, 30, 19, ink[0])
    for y in range(11, 17):
        for x in range(3, 30):
            col = stl[6] if (y <= 12 and x < 22) else (stl[5] if y <= 14 else stl[4])
            c.px(x, y, col)
    c.hline(3, 29, 17, stl[3])
    c.hline(3, 29, 18, stl[2])

    # --- 1) Real-Time PCR Thermal Cycler Analyzer (x=3..15, y=2..15) ---
    c.rect(3, 3, 15, 15, ink[0])
    # Top plane with dark sliding heated block lid (y=4..7)
    c.rect(4, 4, 14, 7, wht[5])
    c.hline(4, 13, 4, wht[6])
    c.rect(6, 5, 12, 7, kur[2])   # heated PCR reaction block cover
    c.hline(7, 11, 5, kur[4])
    # Front sloped instrument face (y=8..14)
    c.rect(4, 8, 14, 14, cwh[3])
    c.vline(4, 8, 14, wht[4])
    # Glowing cyan PCR amplification curve screen (x=5..11, y=9..13)
    c.rect(5, 9, 11, 13, kur[0])
    c.rect(6, 10, 10, 12, tel[1])
    # Sigmoidal glowing PCR curve!
    c.px(6, 12, tel[4])
    c.px(7, 12, tel[5])
    c.px(8, 11, grn[4])
    c.px(9, 10, grn[5])
    c.px(10, 10, grn[5])
    # Power & cycle indicator LEDs
    c.px(13, 9, grn[5])
    c.px(13, 11, cha[7])
    c.px(13, 13, kur[2])

    # --- 2) Glowing Micro-Centrifuge (x=16..24, y=4..15) ---
    c.rect(16, 5, 24, 15, ink[0])
    c.rect(17, 9, 23, 14, wht[4])
    c.vline(17, 9, 14, wht[5])
    # Glowing circular translucent blue-cyan rotor dome (x=17..23, y=5..9)
    c.ellipse(20.0, 7.0, 3.6, 2.5, ink[0])
    c.ellipse(20.0, 7.0, 2.7, 1.7, gls[4])
    c.px(19, 6, gls[6])
    c.px(20, 7, tel[5])           # glowing sample rotor spin ring
    c.px(21, 7, tel[4])
    # Front centrifuge keypad
    c.rect(18, 11, 22, 13, kur[1])
    c.px(19, 12, tel[5])
    c.px(21, 12, grn[5])

    # --- 3) Viral Specimen Micro-Vial Rack (x=25..29, y=9..15) ---
    c.rect(25, 10, 29, 15, ink[0])
    c.rect(26, 11, 28, 14, blu[3])
    c.px(26, 9, red[4])           # capped blood/swab vials protruding
    c.px(27, 9, tel[5])
    c.px(28, 9, cha[7])

    # =========================================================================
    # RIGHT: Ultra-Cold -80C Vaccine / Virus Freezer Chest (x=31..45, y=6..29)
    # =========================================================================
    c.rect(31, 6, 45, 29, ink[0])
    # Insulated hinged top lid (y=7..13)
    for y in range(7, 13):
        for x in range(32, 45):
            col = wht[6] if (y <= 8 and x < 41) else (wht[5] if y <= 10 else cwh[4])
            c.px(x, y, col)
    # Recessed top handle grip & orange biohazard warning decal on lid
    c.rect(34, 8, 38, 11, cha[7])
    c.px(36, 9, ink[0])
    c.px(35, 10, aka[5])
    c.px(37, 10, aka[5])
    c.rect(40, 8, 43, 10, stl[3])
    # Thick medical-blue cryogenic gasket collar (y=13..14)
    c.hline(32, 44, 13, blu[4])
    c.hline(32, 44, 14, blu[2])
    # Heavy chrome compression latch on front lip
    c.rect(37, 12, 39, 15, stl[5])
    c.px(38, 13, kur[1])

    # Freezer Front Vertical Body (y=15..28)
    for y in range(15, 29):
        for x in range(32, 45):
            col = wht[4] if x < 35 else (cwh[3] if x < 42 else cwh[2])
            c.px(x, y, col)

    # Digital Cryo Temperature Controller (-80C cyan readout, x=34..42, y=16..20)
    c.rect(34, 16, 42, 20, kur[0])
    c.frame(34, 16, 42, 20, stl[2])
    c.px(35, 18, tel[5])          # '-' minus sign
    c.rect(37, 17, 38, 19, tel[5])  # '8'
    c.rect(40, 17, 41, 19, blu[5])  # '0'
    c.px(41, 15, grn[5])

    # Lower compressor louvered vent grille (x=34..42, y=23..27)
    c.rect(34, 23, 42, 27, stl[2])
    for vy in (24, 26):
        c.hline(35, 41, vy, ink[0])
    c.px(33, 26, red[4])

    # Power cord snaking between table and freezer
    c.px(30, 24, kur[1])
    c.px(30, 25, kur[2])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w02-qur-drum — 32x32px (2x2, Class A)
# 소독액 드럼통·등짐 분무기 스테이션 — Blue chemical disinfectant drums
# beside yellow backpack sprayers and hoses.
# ---------------------------------------------------------------------------
def make_qur_drum() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cha = R["cha"]
    yel = R["yellow"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    tel = R["teal"]

    # Ground shadow
    c.rect(2, 26, 29, 30, ink[0])

    # --- Low Spill-Containment Grate Tray (x=2..29, y=21..29) ---
    c.rect(2, 21, 29, 29, ink[0])
    # Top dark grated deck (y=22..25)
    for y in range(22, 26):
        for x in range(3, 29):
            c.px(x, y, kur[3] if (x + y) % 2 == 0 else kur[1])
    # Front yellow/black chemical spill pallet lip (y=26..28)
    for x in range(3, 29):
        stripe = (x // 2) % 2 == 0
        c.px(x, 26, cha[7] if stripe else kur[2])
        c.px(x, 27, cha[5] if stripe else kur[1])
    c.hline(3, 28, 28, ink[0])

    # --- Back-Left Tall 200L Blue HDPE Disinfectant Drum (x=3..15, y=4..24) ---
    c.rect(3, 6, 15, 23, ink[0])
    for y in range(6, 24):
        c.px(3, y, ink[0])
        c.px(4, y, blu[3])
        c.px(5, y, blu[5])   # bright cylindrical left-front highlight
        c.px(6, y, blu[4])
        c.px(7, y, blu[4])
        c.px(8, y, blu[3])
        c.px(9, y, blu[3])
        c.px(10, y, blu[2])
        c.px(11, y, blu[2])
        c.px(12, y, blu[1])
        c.px(13, y, blu[1])
        c.px(14, y, blu[2])  # rim light
        c.px(15, y, ink[0])
        if y in (11, 17):    # molded HDPE rolling ribs
            c.hline(4, 14, y, blu[1])
            c.px(5, y, blu[4])
            c.px(6, y, blu[3])
    c.hline(4, 14, 24, ink[0])

    # 3/4 Elliptical Blue Drum Top Head (y=3..7)
    c.ellipse(9.0, 5.2, 6.2, 2.4, ink[0])
    c.ellipse(9.0, 5.2, 5.1, 1.6, blu[4])
    c.hline(6, 11, 4, blu[5])
    c.px(12, 5, wht[6])      # white vent bung plug

    # Vertical hand-siphon chemical pump rising from top bung (x=7..10, y=1..5)
    c.vline(8, 1, 5, stl[5])
    c.vline(7, 2, 5, ink[0])
    c.vline(9, 2, 5, ink[0])
    c.hline(6, 10, 1, red[4])  # red pump T-handle
    c.px(10, 3, stl[4])        # spout

    # Chemical GHS diamond hazard label on big blue drum (x=5..10, y=12..16)
    c.rect(5, 12, 10, 16, wht[5])
    c.px(7, 13, red[4])
    c.px(6, 14, cha[7])
    c.px(8, 14, blu[3])
    c.hline(6, 9, 15, kur[2])

    # --- Mid-Front Smaller Blue Disinfectant Jerrycan (x=11..18, y=12..25) ---
    c.rect(11, 13, 18, 25, ink[0])
    for y in range(14, 25):
        for x in range(12, 18):
            col = blu[4] if x <= 13 else (blu[3] if x <= 15 else blu[2])
            c.px(x, y, col)
    c.hline(12, 17, 13, blu[5])  # top plane of jerrycan
    c.rect(13, 11, 15, 12, red[4])  # red screw cap
    c.rect(13, 17, 16, 20, cha[7])  # yellow disinfectant label
    c.px(14, 18, ink[0])

    # --- Right: Bright Yellow Backpack Disinfectant Sprayer (x=19..28, y=9..25) ---
    c.rect(19, 10, 28, 25, ink[0])
    # Top fill cap & molded shoulder (y=9..12)
    c.rect(22, 9, 25, 10, ink[0])
    c.hline(23, 24, 9, blu[4])   # blue filter screw lid
    c.hline(20, 27, 11, yel[4])  # bright top plane of yellow tank
    c.hline(20, 27, 12, cha[7])
    # Yellow contoured tank body (y=13..24)
    for y in range(13, 25):
        for x in range(20, 28):
            if y >= 22:
                col = kur[2] if x > 22 else kur[3]  # dark ergonomic base skirt
            elif x <= 21:
                col = yel[4]
            elif x <= 25:
                col = cha[7] if y < 19 else cha[6]
            else:
                col = cha[5]
            c.px(x, y, col)
    # Translucent white fluid-level sight strip & cyan disinfectant level
    c.vline(24, 14, 20, wht[5])
    c.vline(24, 17, 20, tel[4])
    # Red/orange biohazard badge on sprayer tank
    c.rect(21, 15, 22, 17, aka[5])
    # Black padded shoulder strap loop visible on left side of sprayer
    c.vline(19, 14, 22, kur[1])
    c.px(20, 16, kur[1])
    c.px(20, 20, kur[1])

    # Upright stainless sprayer lance/wand clipped on right (x=28..30, y=5..24)
    c.vline(29, 5, 24, stl[5])
    c.vline(30, 7, 24, ink[0])
    c.px(29, 5, cha[7])          # brass cone mist nozzle tip
    c.px(28, 6, cha[6])
    c.rect(28, 17, 29, 19, red[3])  # trigger handle

    # Black flexible rubber hose looping from drum & sprayer base (y=23..26)
    c.hline(17, 22, 25, kur[1])
    c.px(16, 24, kur[2])
    c.hline(25, 28, 24, kur[1])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w02-qur-suit — 32x48px (2x3, Class A)
# 방호복(레벨D)·고글 걸린 탈의 랙 — Steel rack hung with white hooded
# hazmat coveralls, respirators, and yellow boots.
# ---------------------------------------------------------------------------
def make_qur_suit() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    yel = R["yellow"]
    blu = R["blue"]
    gls = R["glass"]
    pnk = R["pink"]
    red = R["red"]

    # Ground contact shadow
    c.rect(2, 42, 29, 46, ink[0])

    # --- 3/4 Rolling Steel Garment / PPE Rack Frame (x=3..28, y=3..45) ---
    # Bottom rolling H-base & wire boot shelf (y=38..44)
    c.rect(3, 38, 28, 43, ink[0])
    c.hline(4, 27, 39, stl[4])
    c.hline(4, 27, 40, stl[2])
    c.hline(4, 27, 41, stl[3])
    # 4 caster wheels
    for wx in (4, 26):
        c.rect(wx, 43, wx + 1, 45, ink[0])
        c.px(wx, 44, kur[2])

    # Left & right vertical chrome uprights (x=4..5, x=26..27, y=5..40)
    for y in range(5, 40):
        c.px(3, y, ink[0])
        c.px(4, y, stl[5])
        c.px(5, y, ink[0])
        c.px(26, y, ink[0])
        c.px(27, y, stl[4])
        c.px(28, y, ink[0])

    # Top 3/4 shelf & garment hanging rail (x=3..28, y=4..9)
    c.rect(3, 4, 28, 8, ink[0])
    c.hline(4, 27, 5, stl[6])   # top shelf front-top highlight
    c.hline(4, 27, 6, stl[4])
    c.hline(5, 26, 8, stl[5])   # lower chrome hanger rod

    # --- Top Shelf PPE Gear: Nitrile Glove Box & Anti-Fog Goggles (y=1..5) ---
    # Blue nitrile glove dispenser box (x=6..13, y=1..5)
    c.rect(6, 1, 13, 5, ink[0])
    c.hline(7, 12, 2, blu[5])
    c.rect(7, 3, 12, 4, blu[3])
    c.hline(9, 10, 3, wht[6])   # white glove tissue slot
    # Clear polycarbonate safety goggles on right of top shelf (x=16..24, y=2..5)
    c.rect(16, 2, 24, 5, ink[0])
    c.rect(17, 3, 19, 4, gls[5])
    c.px(20, 3, wht[5])
    c.rect(21, 3, 23, 4, gls[6])

    # --- Two Hanging White Level-D Hooded Hazmat Coveralls (y=8..37) ---
    # Hanger hooks on rod
    c.px(11, 8, stl[6])
    c.px(20, 8, stl[6])

    # 1) Left Level-D Hazmat Suit (x=6..16, y=9..36) — Blue taped seams + respirator
    # Hood (x=8..14, y=9..14)
    c.rect(8, 9, 14, 14, ink[0])
    c.rect(9, 10, 13, 13, wht[5])
    c.hline(9, 12, 10, wht[6])
    c.rect(10, 11, 12, 13, ink[1])  # hollow hood opening
    # Hanging P100 half-face respirator & pink filter cartridges at neck (x=9..13, y=13..16)
    c.rect(10, 13, 12, 15, kur[3])
    c.px(9, 14, pnk[4])             # left pink P100 filter disc
    c.px(13, 14, pnk[3])            # right pink P100 filter disc

    # Torso & hanging sleeves (x=6..16, y=15..27)
    c.rect(6, 15, 16, 27, ink[0])
    for y in range(15, 27):
        for x in range(7, 16):
            if x == 7:
                col = wht[6] if y < 22 else wht[5]  # left sleeve highlight
            elif x == 8:
                col = cwh[2]                         # sleeve crease
            elif x == 11:
                col = blu[4] if y < 25 else wht[4]   # Level-D blue heat-sealed zipper tape!
            elif x >= 14:
                col = cwh[3]
            else:
                col = wht[5] if y < 21 else wht[4]
            c.px(x, y, col)
    # Elasticated sleeve cuffs
    c.px(7, 26, blu[3])
    c.px(15, 26, blu[3])
    # Trouser legs hanging down (x=7..15, y=27..36)
    c.rect(7, 27, 15, 36, ink[0])
    for y in range(27, 36):
        c.px(8, y, wht[5])
        c.px(9, y, wht[4])
        c.px(10, y, cwh[3])
        c.px(11, y, ink[0] if y >= 29 else cwh[2])  # leg gap
        c.px(12, y, wht[4])
        c.px(13, y, cwh[3])
        c.px(14, y, cwh[2])

    # 2) Right Level-D Hazmat Suit (x=16..25, y=10..36) — Yellow high-vis biohazard tape + goggles
    # Hood (x=18..23, y=10..15)
    c.rect(18, 10, 23, 15, ink[0])
    c.rect(19, 11, 22, 14, wht[5])
    c.rect(20, 12, 21, 14, ink[1])
    # Hanging clear-blue safety goggles around neck (x=19..22, y=15..16)
    c.hline(19, 22, 15, gls[5])
    c.px(20, 15, gls[6])

    # Torso & sleeves (x=16..25, y=16..27)
    c.rect(16, 16, 25, 27, ink[0])
    for y in range(16, 27):
        for x in range(17, 25):
            if x == 20:
                col = cha[7] if y < 25 else wht[4]  # yellow barrier storm-flap tape
            elif y == 19 and 18 <= x <= 23:
                col = cha[6]                        # chest reflective quarantine band
            elif x == 24:
                col = cwh[2]
            elif x == 17:
                col = wht[5]
            else:
                col = wht[4] if x < 22 else cwh[3]
            c.px(x, y, col)
    # Red ID/quarantine badge on right suit chest
    c.px(22, 18, red[4])
    # Trouser legs (x=17..24, y=27..36)
    c.rect(17, 27, 24, 36, ink[0])
    for y in range(27, 36):
        c.px(18, y, wht[4])
        c.px(19, y, cwh[3])
        c.px(20, y, ink[0] if y >= 29 else cwh[2])
        c.px(21, y, ink[0] if y >= 29 else cwh[2])
        c.px(22, y, wht[4])
        c.px(23, y, cwh[2])

    # --- Two Pairs of Yellow Hazmat Rubber Boots on Bottom Shelf (y=36..43) ---
    for bx in (7, 12, 17, 21):
        c.rect(bx, 36, bx + 3, 43, ink[0])
        c.vline(bx + 1, 37, 41, yel[4] if bx in (7, 17) else cha[7])
        c.vline(bx + 2, 37, 41, cha[6])
        c.hline(bx + 1, bx + 2, 42, kur[1])  # thick black chemical sole

    return c


# ---------------------------------------------------------------------------
# 8. oz-w02-qur-sign — 48x32px (3x2, Class A)
# 노란 '출입금지 격리구역' 경고 전광판 — Wheeled solar warning signboard
# flashing amber quarantine alert stripes.
# ---------------------------------------------------------------------------
def make_qur_sign() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    yel = R["yellow"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    grn = R["green"]

    # Ground contact shadow
    c.rect(5, 26, 42, 30, ink[0])

    # --- Wheeled Heavy-Duty Stanchion Trailer Base (x=6..41, y=21..29) ---
    # Left & right rubber tires (x=7..10, x=37..40, y=23..29)
    for wx in (7, 37):
        c.rect(wx, 23, wx + 3, 29, ink[0])
        c.rect(wx + 1, 24, wx + 2, 28, kur[2])
        c.px(wx + 1, 26, stl[4])  # wheel hub
    # Outrigger steel chassis bar & yellow/black bumper (x=10..37, y=24..27)
    c.rect(10, 24, 37, 27, ink[0])
    for x in range(11, 37):
        stripe = (x // 2) % 2 == 0
        c.px(x, 25, cha[7] if stripe else kur[1])
        c.px(x, 26, stl[2])
    # Center steel battery box under signboard (x=18..29, y=21..26)
    c.rect(18, 21, 29, 26, ink[0])
    c.rect(19, 22, 28, 25, stl[3])
    c.hline(19, 28, 22, stl[4])
    c.px(21, 23, grn[5])          # solar charge LED
    c.px(23, 23, cha[7])          # battery status LED
    # Orange wheel chock blocks at bottom corners
    c.rect(11, 27, 13, 28, aka[5])
    c.rect(34, 27, 36, 28, aka[5])

    # --- Top Tilted 3/4 Solar Panel Array (x=14..33, y=1..6) ---
    c.rect(14, 1, 33, 5, ink[0])
    c.frame(15, 2, 32, 4, stl[5])
    for x in range(16, 32):
        c.px(x, 2, blu[3] if x % 4 != 0 else gls[5])
        c.px(x, 3, nav[2] if x % 4 != 0 else gls[4])
    c.px(17, 2, gls[6])           # sky glint on solar glass
    c.px(18, 2, gls[5])
    # Solar mount mast struts
    c.vline(20, 5, 6, stl[4])
    c.vline(27, 5, 6, stl[4])

    # Twin Flashing Amber Warning Beacons on Top Corners (x=8..11, x=36..39, y=3..6)
    for bx in (8, 36):
        c.rect(bx, 3, bx + 3, 6, ink[0])
        c.rect(bx + 1, 4, bx + 2, 5, cha[7])
        c.px(bx + 1, 4, yel[5])
        c.px(bx + 2, 5, aka[6])

    # --- Main 3/4 Electronic LED Warning Signboard Cabinet (x=7..40, y=6..22) ---
    c.rect(7, 6, 40, 22, ink[0])
    # Visible 3/4 top edge of steel cabinet (y=7)
    c.hline(8, 39, 7, stl[4])
    c.hline(8, 28, 7, stl[5])
    # Right side depth bevel (x=39)
    c.vline(39, 8, 21, kur[2])

    # Top & Bottom Yellow/Black Quarantine Hazard Stripes (y=8..9 and y=20..21)
    for x in range(8, 39):
        top_s = ((x + 8) // 2) % 2 == 0
        bot_s = ((x + 20) // 2) % 2 == 0
        c.px(x, 8, cha[7] if top_s else kur[1])
        c.px(x, 9, cha[6] if top_s else kur[0])
        c.px(x, 20, cha[7] if bot_s else kur[1])
        c.px(x, 21, cha[5] if bot_s else kur[0])

    # Recessed Dark LED Matrix Display Screen (x=9..38, y=10..19)
    c.rect(9, 10, 38, 19, kur[0])
    c.hline(9, 37, 10, ink[0])

    # Left Screen Zone: Glowing Amber/Red Biohazard Warning Icon (x=10..17, y=11..18)
    draw_biohazard_7x7(c, 13, 14, cha[7], kur[0])
    c.px(13, 11, yel[5])
    c.px(11, 16, aka[6])
    c.px(15, 16, aka[6])

    # Vertical amber divider bar
    c.vline(18, 11, 18, cha[4])

    # Right Screen Zone: Crisp Korean LED Matrix Characters "격리" + Red Alert Bar (x=20..36, y=11..18)
    # '격' (x=20..26, y=11..16)
    c.hline(20, 23, 11, yel[5])   # ㄱ top
    c.vline(23, 11, 13, cha[7])   # ㄱ down
    c.hline(24, 25, 12, cha[7])   # ㅕ strokes
    c.hline(24, 25, 13, cha[7])
    c.vline(26, 11, 14, yel[5])   # ㅣ vertical
    c.hline(21, 26, 15, cha[7])   # 받침 ㄱ
    c.px(26, 16, cha[7])

    # '리' (x=29..35, y=11..16)
    c.hline(29, 32, 11, yel[5])   # ㄹ top
    c.px(32, 12, cha[7])
    c.hline(29, 32, 13, cha[7])   # ㄹ mid
    c.px(29, 14, cha[7])
    c.hline(29, 32, 15, cha[7])   # ㄹ bottom
    c.vline(35, 11, 16, yel[5])   # ㅣ vertical

    # Red "출입금지" high-alert LED ticker underline (x=20..36, y=17..18)
    for tx in (20, 21, 23, 24, 25, 27, 28, 30, 31, 33, 34, 35):
        c.px(tx, 18, red[4] if tx % 2 == 0 else aka[6])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w02-qur-bag — 48x32px (3x2, Class A)
# 밀봉된 방역 폐기물·위험물 적재 팔레트 — Pallet stacked with bright
# orange-and-yellow sealed biohazard containment tubs.
# ---------------------------------------------------------------------------
def make_qur_bag() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    wht = R["white"]
    cha = R["cha"]
    yel = R["yellow"]
    aka = R["aka"]
    mpl = R["maple"]
    red = R["red"]
    gls = R["glass"]
    wod = R["wood"]
    ced = R["cedar"]

    # Ground contact shadow beneath wooden shipping pallet
    c.rect(2, 26, 45, 30, ink[0])

    # --- 3/4 Heavy Wooden Shipping Pallet (x=3..44, y=19..29) ---
    c.rect(3, 19, 44, 28, ink[0])
    # Top deck slats visible around cargo edges (y=20..24)
    for y in range(20, 25):
        slat = (y != 22)
        for x in range(4, 44):
            c.px(x, y, (ced[4] if x < 24 else ced[3]) if slat else wod[1])
    # Front pallet thickness: 3 solid wood blocks + 2 dark forklift slots (y=25..27)
    for y in range(25, 28):
        for x in range(4, 44):
            if 9 <= x <= 18 or 29 <= x <= 38:
                col = ink[0] if y >= 26 else wod[1]  # dark forklift slot
            else:
                col = wod[4] if y == 25 else wod[3]
            c.px(x, y, col)
    c.hline(4, 43, 28, ink[0])

    # =========================================================================
    # BACK / UPPER TIER: Stacked Orange Tub & Tied Biohazard Autoclave Bags
    # =========================================================================
    # 1) Upper-Left Stacked Orange Containment Tub (x=7..23, y=3..12)
    c.rect(7, 3, 23, 12, ink[0])
    # Bright yellow snap-on lid top plane (y=4..6)
    c.rect(8, 4, 22, 6, cha[7])
    c.hline(8, 21, 4, yel[4])
    c.px(10, 6, kur[1])  # black latch clip
    c.px(20, 6, kur[1])
    # Orange front tub wall (y=7..11)
    c.rect(8, 7, 22, 11, aka[5])
    c.vline(8, 7, 11, aka[6])
    c.rect(13, 8, 17, 10, cha[7])
    c.px(15, 9, ink[0])

    # 2) Back-Right Pair of Plump Sealed Orange & Yellow Biohazard Bags (x=24..42, y=2..17)
    # Tall plump orange biohazard bag (x=24..34, y=2..14)
    c.ellipse(29.0, 9.5, 5.2, 4.8, ink[0])
    c.ellipse(29.0, 9.5, 4.2, 3.8, aka[5])
    c.ellipse(28.0, 8.5, 2.5, 2.2, aka[6])
    c.px(27, 7, aka[7])
    # Tied bag neck & flared ears at top (x=27..31, y=2..5)
    c.rect(27, 2, 31, 5, ink[0])
    c.px(28, 2, aka[6])
    c.px(30, 2, aka[5])
    c.hline(28, 30, 4, kur[1])   # black zip-tie cinch

    # Adjacent plump yellow biohazard waste bag on far right (x=33..43, y=6..21)
    c.ellipse(38.0, 15.0, 5.0, 5.5, ink[0])
    c.ellipse(38.0, 15.0, 4.0, 4.5, cha[6])
    c.ellipse(37.0, 13.8, 2.4, 2.6, cha[7])
    c.px(36, 12, yel[4])
    # Tied bag neck (x=36..40, y=6..9)
    c.rect(36, 6, 40, 9, ink[0])
    c.px(37, 6, yel[4])
    c.px(39, 7, cha[7])
    c.hline(37, 39, 8, red[4])   # red biohazard tape tie
    # Mini black biohazard trefoil printed on yellow bag belly
    c.px(38, 15, ink[0])
    c.px(37, 17, ink[0])
    c.px(39, 17, ink[0])

    # =========================================================================
    # FRONT TIER: Rigid Sealed Biohazard Containment Tubs
    # =========================================================================
    # 3) Front-Left Large Bright-Orange Biohazard Crate with Yellow Lid (x=5..22, y=10..24)
    c.rect(5, 10, 22, 24, ink[0])
    # Yellow molded snap lid (x=5..22, y=10..14)
    c.rect(6, 11, 21, 13, cha[7])
    c.hline(6, 20, 11, yel[4])
    c.hline(6, 21, 14, cha[5])
    # Black locking safety clasps on front of lid
    c.rect(8, 13, 9, 15, kur[1])
    c.rect(18, 13, 19, 15, kur[1])
    # Tapered bright orange containment body (x=6..21, y=15..23)
    for y in range(15, 24):
        for x in range(6, 22):
            col = aka[6] if x <= 8 else (aka[5] if x <= 18 else mpl[4])
            c.px(x, y, col)
    # Crisp Biohazard Warning Placard on front orange tub (x=10..17, y=16..22)
    c.rect(10, 16, 17, 22, cha[7])
    draw_biohazard_7x7(c, 13, 19, ink[0], cha[7])

    # 4) Front-Center/Right Rigid Yellow Biohazard Tub with Red-Orange Lid (x=22..37, y=11..24)
    c.rect(22, 11, 37, 24, ink[0])
    # Red-orange lid top plane (y=12..14)
    c.rect(23, 12, 36, 14, mpl[5])
    c.hline(23, 35, 12, aka[6])
    c.px(25, 14, kur[1])
    c.px(34, 14, kur[1])
    # Yellow containment tub body (y=15..23)
    for y in range(15, 24):
        for x in range(23, 37):
            col = yel[4] if x <= 24 else (cha[7] if x <= 33 else cha[5])
            c.px(x, y, col)
    # White manifest barcode label + red biohazard badge (x=26..33, y=16..21)
    c.rect(26, 16, 33, 21, wht[5])
    c.rect(27, 17, 29, 19, red[3])
    c.px(28, 18, cha[7])
    c.hline(31, 32, 17, kur[1])
    c.hline(31, 32, 19, kur[2])

    # Clear stretch-wrap / cargo strapping band securing tubs to pallet
    c.vline(14, 23, 25, kur[1])
    c.vline(30, 23, 25, kur[1])
    c.hline(7, 36, 17, gls[5])   # translucent wrap glint highlight across middle
    # Restore placard clarity over wrap line
    draw_biohazard_7x7(c, 13, 19, ink[0], cha[7])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w02-qur-tape — 48x32px (3x2, Class C, decal)
# 격리 구역 노란 방역 통제선·표식(바닥) — Walkable asphalt marked with bold
# yellow quarantine stencil and biohazard icon.
# Class C decal: flat walkable ground overlay, NO 3D elevation, NO drop shadow!
# ---------------------------------------------------------------------------
def make_qur_tape() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    tar = R["tarmac"]
    con = R["concrete"]
    kur = R["kuro"]
    cha = R["cha"]
    yel = R["yellow"]
    aka = R["aka"]
    red = R["red"]

    # Irregular organic worn-asphalt patch footprint (no rectangular sticker border, zero drop shadow)
    for y in range(2, 30):
        # Soft ragged horizontal margins so decal blends organically into dark street tiles
        margin_l = 2 + ((y * 7 + 3) % 3) + (2 if y in (2, 29) else 0)
        margin_r = 45 - ((y * 5 + 1) % 3) - (2 if y in (2, 29) else 0)
        for x in range(margin_l, margin_r + 1):
            if (y == 2 or y == 29) and (x % 3 == 0):
                continue
            # Asphalt aggregate grain texture
            h = (x * 13 + y * 29) % 11
            if h == 0:
                col = tar[3]
            elif h <= 3:
                col = asp[2]
            elif h <= 8:
                col = tar[1]
            else:
                col = asp[1]
            c.px(x, y, col)

    # Subtle hairline asphalt crack & dried white disinfectant powder speckles
    c.line(18, 4, 22, 10, asp[0])
    c.line(22, 10, 21, 15, asp[0])
    for sx, sy in [(7, 12), (9, 20), (24, 9), (39, 12), (41, 20), (33, 22)]:
        c.px(sx, sy, con[2])

    # --- Top & Bottom Painted Yellow/Black Quarantine Hazard Control Lines ---
    for band_y in (4, 24):
        for dy in range(4):
            y = band_y + dy
            for x in range(4, 44):
                if c.get_alpha(x, y) == 0:
                    continue
                # Diagonal hazard road-marking chevrons with realistic boot/tire wear scuffs
                scuff = ((x * 17 + y * 11) % 19 == 0)
                if scuff:
                    c.px(x, y, asp[2])
                    continue
                stripe = ((x + y) // 3) % 2 == 0
                if stripe:
                    col = yel[4] if dy == 1 else (cha[7] if dy in (0, 2) else cha[6])
                else:
                    col = kur[1] if dy in (1, 2) else asp[0]
                c.px(x, y, col)

    # Dashed inner yellow stencil border lines (y=9 and y=22)
    for x in range(6, 42):
        if (x // 3) % 2 == 0:
            c.px(x, 9, cha[6])
            c.px(x, 22, cha[6])

    # --- Left Floor Zone: Bold Stenciled Yellow Biohazard Trefoil (center x=14, y=15) ---
    draw_biohazard_11x11(c, 14, 15, cha[7], yel[4], tar[1])

    # --- Right Floor Zone: Stenciled Warning Box ("격리" / Caution Bars, x=23..41, y=11..20) ---
    c.frame(23, 11, 41, 20, cha[6])
    # Red-orange painted alert accent bar on left of stencil box
    c.rect(25, 13, 26, 18, aka[5])
    c.px(25, 13, red[4])

    # Bold yellow asphalt-stenciled Korean block glyphs "격리" (x=28..39, y=13..18)
    # '격'
    c.hline(28, 30, 13, yel[4])
    c.vline(30, 13, 15, cha[7])
    c.px(31, 14, cha[7])
    c.vline(32, 13, 16, yel[4])
    c.hline(29, 32, 17, cha[7])
    c.px(32, 18, cha[6])
    # '리'
    c.hline(35, 37, 13, yel[4])
    c.px(37, 14, cha[7])
    c.hline(35, 37, 15, cha[7])
    c.px(35, 16, cha[7])
    c.hline(35, 37, 17, cha[7])
    c.vline(39, 13, 18, yel[4])

    # Torn loose strip of yellow caution barrier tape stuck flat at lower-left tarmac (x=7..16, y=27..28)
    for tx in range(7, 16):
        c.px(tx, 28, cha[7] if (tx % 2 == 0) else kur[1])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w02-qur-tent", 4, 3, "Class A", make_qur_tent),
    ("oz-w02-qur-gate", 3, 3, "Class A", make_qur_gate),
    ("oz-w02-qur-desk", 3, 2, "Class A", make_qur_desk),
    ("oz-w02-qur-cots", 3, 2, "Class A", make_qur_cots),
    ("oz-w02-qur-lab", 3, 2, "Class A", make_qur_lab),
    ("oz-w02-qur-drum", 2, 2, "Class A", make_qur_drum),
    ("oz-w02-qur-suit", 2, 3, "Class A", make_qur_suit),
    ("oz-w02-qur-sign", 3, 2, "Class A", make_qur_sign),
    ("oz-w02-qur-bag", 3, 2, "Class A", make_qur_bag),
    ("oz-w02-qur-tape", 3, 2, "Class C (decal)", make_qur_tape),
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
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz02_hospital_school_quarantine - Batch oz02_b03 Quarantine Props (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
