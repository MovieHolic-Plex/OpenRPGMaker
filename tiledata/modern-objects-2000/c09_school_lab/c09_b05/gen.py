#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for Modern Objects 2000 — Batch c09_b05
(전자공학·로보틱스·컴퓨터실 10종).

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Alpha: binary (0 or 255), zero pure black (#000000).
Perspective: Form-Class A/B/C physical-depth 3/4 orthographic top-down.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAW_PAL = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must never exist in palette"


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.01)
                ny = (y - cy) / max(ry, 0.01)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def ground_shadow(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Opaque warm-dark contact shadow (top-left light -> right/bottom bias)."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                if self.get(x, y)[3] == 0:
                    tone = P["pavement"][0] if (y < y1 and x < x1) else P["pavement"][1]
                    self.set(x, y, tone)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c09-electronics-bench (3x2 = 48x32, Class B)
# Engineering lab workbench with glowing green-waveform oscilloscope,
# bench power supply, soldering iron, and circuit boards
# ---------------------------------------------------------------------------
def make_electronics_bench() -> Path:
    c = Canvas(48, 32)
    c.ground_shadow(2, 29, 46, 31)

    # Sturdy Class B workbench base (x=2..45, strictly vertical sides)
    c.rect(2, 20, 5, 30, P["steel"][1])
    c.vline(3, 21, 29, P["steel"][3])
    c.vline(4, 21, 29, P["steel"][2])
    c.hline(2, 5, 30, P["kuro"][0])

    c.rect(42, 20, 45, 30, P["steel"][1])
    c.vline(43, 21, 29, P["steel"][3])
    c.vline(44, 21, 29, P["steel"][2])
    c.hline(42, 45, 30, P["kuro"][0])

    # Back modesty panel & under-bench multi-outlet power strip (x=6..28, y=21..26)
    c.rect(6, 21, 28, 25, P["kuro"][1])
    c.hline(6, 28, 25, P["steel"][1])
    c.rect(9, 22, 22, 24, P["coolwhite"][2])
    c.set(10, 23, P["red"][4])
    for sx in (13, 16, 19):
        c.set(sx, 23, P["kuro"][1])
    c.line(22, 23, 25, 27, P["kuro"][0])
    c.line(25, 27, 28, 25, P["kuro"][1])
    c.hline(6, 28, 27, P["steel"][1])

    # Right under-bench 2-drawer engineering tool cabinet (x=29..42, y=21..29)
    c.frame(29, 21, 42, 29, P["navy"][0])
    c.rect(30, 21, 41, 28, P["blue"][2])
    c.hline(30, 41, 24, P["navy"][0])
    c.hline(30, 41, 25, P["blue"][3])
    c.hline(30, 41, 21, P["blue"][3])
    c.hline(34, 37, 22, P["steel"][5])
    c.hline(34, 37, 27, P["steel"][5])

    # Heavy butcher-block birch workbench top (x=2..45, y=12..19)
    c.frame(2, 12, 45, 19, P["wood"][1])
    c.rect(3, 13, 44, 18, P["cedar"][4])
    c.hline(3, 44, 13, P["cedar"][5])
    c.vline(3, 13, 18, P["cedar"][5])
    for gx in (5, 37, 40):
        c.hline(gx, gx + 2, 16, P["cedar"][3])
    c.hline(3, 44, 19, P["cedar"][6])
    c.hline(2, 45, 20, P["wood"][0])

    # Green ESD anti-static soldering mat on top surface (x=6..36, y=14..18)
    c.rect(6, 14, 35, 18, P["teal"][2])
    c.hline(6, 35, 14, P["teal"][3])
    c.frame(6, 14, 35, 18, P["teal"][1])
    c.set(7, 17, P["yellow"][4])  # ESD ground snap button

    # --- Instrument 1: Digital Oscilloscope (left-back, x=4..19, y=3..14) ---
    c.frame(4, 3, 19, 14, P["coolwhite"][0])
    c.rect(5, 4, 18, 13, P["coolwhite"][4])
    c.hline(5, 18, 4, P["white"][6])
    c.hline(5, 18, 5, P["coolwhite"][3])
    # Top carry handle
    c.hline(9, 14, 2, P["steel"][3])
    c.set(9, 3, P["steel"][1])
    c.set(14, 3, P["steel"][1])
    # Dark graticule screen (x=5..13, y=6..12)
    c.rect(5, 6, 13, 12, P["green"][0])
    c.hline(5, 13, 9, P["green"][1])
    c.vline(9, 6, 12, P["green"][1])
    # Continuous glowing green sine waveform!
    wave = [
        (5, 9), (6, 8), (7, 7), (8, 7), (9, 9),
        (10, 11), (11, 11), (12, 9), (13, 7),
    ]
    for wx, wy in wave:
        c.set(wx, wy, P["green"][5])
    c.set(7, 8, P["green"][3])
    c.set(10, 10, P["green"][3])
    # Right control knobs & CH1/CH2 BNC jacks (x=14..18, y=6..12)
    c.rect(14, 6, 18, 12, P["coolwhite"][3])
    c.set(15, 7, P["white"][6])
    c.set(17, 7, P["white"][6])
    c.set(15, 9, P["yellow"][4])
    c.set(17, 9, P["glass"][5])
    c.set(15, 11, P["red"][3])
    c.set(17, 11, P["blue"][4])

    # --- Instrument 2: DC Bench Power Supply (center-back, x=21..31, y=4..14) ---
    c.frame(21, 4, 31, 14, P["kuro"][0])
    c.rect(22, 5, 30, 13, P["coolwhite"][3])
    c.hline(22, 30, 5, P["white"][5])
    c.hline(22, 30, 6, P["coolwhite"][4])
    c.rect(22, 7, 30, 10, P["kuro"][1])
    c.hline(23, 26, 8, P["red"][4])
    c.hline(23, 25, 9, P["red"][5])
    c.hline(27, 29, 8, P["green"][5])
    c.hline(27, 29, 9, P["green"][4])
    c.set(23, 11, P["kuro"][3])
    c.set(25, 11, P["kuro"][3])
    c.set(28, 12, P["red"][3])
    c.set(29, 12, P["kuro"][1])
    c.set(22, 12, P["green"][4])

    # --- Foreground on ESD Mat: Circuit Board, Breadboard & Probe Leads ---
    c.rect(12, 15, 21, 17, P["foliage"][3])
    c.hline(12, 21, 15, P["foliage"][4])
    c.rect(15, 15, 18, 16, P["kuro"][1])  # DIP IC chip
    c.set(13, 16, P["yellow"][4])         # gold pin header
    c.set(20, 16, P["red"][4])            # glowing test LED
    c.set(19, 17, P["steel"][5])
    # White solderless breadboard (x=23..29, y=15..17)
    c.rect(23, 15, 29, 17, P["white"][5])
    c.hline(24, 28, 16, P["kuro"][3])
    c.set(25, 15, P["blue"][4])
    c.set(27, 15, P["orange"][4])
    # Probe wires
    c.line(15, 12, 15, 15, P["red"][3])
    c.line(28, 13, 26, 15, P["yellow"][3])

    # --- Instrument 3: Soldering Station & Coiled Iron Stand (right, x=33..44) ---
    c.frame(33, 8, 39, 14, P["blue"][0])
    c.rect(34, 9, 38, 13, P["blue"][3])
    c.hline(34, 38, 9, P["blue"][4])
    c.rect(35, 10, 37, 11, P["kuro"][1])
    c.set(36, 10, P["orange"][4])
    c.set(35, 12, P["yellow"][4])
    # Iron holder base & brass wool tip cleaner (x=39..44, y=12..17)
    c.frame(39, 13, 43, 17, P["kuro"][1])
    c.rect(40, 14, 42, 16, P["yellow"][3])
    c.set(40, 14, P["yellow"][5])
    # Coiled spring barrel & angled soldering iron
    c.set(40, 12, P["steel"][4])
    c.set(41, 11, P["steel"][5])
    c.line(44, 6, 40, 12, P["steel"][5])
    c.line(44, 6, 42, 9, P["blue"][4])      # blue grip handle
    c.set(43, 7, P["yellow"][4])            # collar nut
    c.set(40, 12, P["white"][6])            # hot tinned tip
    # Tiny cyan solder wire spool at front-right (x=36..37, y=15..17)
    c.rect(36, 15, 37, 17, P["teal"][4])
    c.hline(36, 37, 15, P["white"][5])

    return c.save("mo2k-c09-electronics-bench")


# ---------------------------------------------------------------------------
# 2. mo2k-c09-robot-arm-cell (2x3 = 32x48, Class C)
# University robotics workbench mounting an orange-and-white articulated
# 6-axis educational robotic arm over a test grid
# ---------------------------------------------------------------------------
def make_robot_arm_cell() -> Path:
    c = Canvas(32, 48)
    c.ground_shadow(2, 44, 30, 47)

    # --- Class C Aluminum T-Slot Robotics Cell Table (y=24..46, x=2..29) ---
    # Back legs offset higher & darker (y=34..42) for true 3/4 depth
    c.rect(5, 34, 6, 42, P["steel"][2])
    c.rect(25, 34, 26, 42, P["steel"][2])
    c.hline(6, 25, 40, P["steel"][1])

    # Lower shelf holding black robot servo controller box (x=6..25, y=35..42)
    c.rect(6, 39, 25, 42, P["steel"][2])
    c.hline(6, 25, 39, P["steel"][3])
    c.frame(8, 35, 22, 40, P["kuro"][0])
    c.rect(9, 36, 21, 39, P["kuro"][2])
    c.set(10, 37, P["green"][5])   # servo ready LED
    c.set(12, 37, P["orange"][4])  # bus active LED
    c.hline(15, 20, 37, P["steel"][4])
    c.hline(15, 20, 38, P["kuro"][1])

    # Front T-slot aluminum legs (x=2..4, x=27..29, y=34..45)
    for lx in (2, 27):
        c.rect(lx, 34, lx + 2, 45, P["steel"][2])
        c.vline(lx + 1, 34, 44, P["steel"][5])
        c.hline(lx, lx + 2, 45, P["kuro"][1])

    # Deep 3/4 Optical Breadboard / Test Grid Tabletop (x=2..29, y=24..33)
    c.frame(2, 24, 29, 33, P["steel"][1])
    c.rect(3, 25, 28, 31, P["kuro"][2])
    c.hline(3, 28, 24, P["steel"][5])
    c.hline(3, 28, 32, P["steel"][5])  # crisp 1px front aluminum rail
    c.hline(2, 29, 33, P["steel"][1])  # 1px under-rail eave shadow

    # Precision calibration test grid lines & M6 mounting dots (y=25..31)
    for gx in range(6, 27, 3):
        c.vline(gx, 25, 31, P["kuro"][3])
    for gy in (26, 28, 30):
        c.hline(4, 27, gy, P["kuro"][3])
    for gx in (15, 18, 21, 24):
        c.set(gx, 26, P["steel"][4])
        c.set(gx, 30, P["steel"][4])

    # Pick-and-place test workpieces on right half of grid!
    # 1) Glowing cyan calibration cube directly below open gripper (x=21..23, y=27..29)
    c.rect(21, 28, 23, 30, P["kuro"][0])     # cube contact shadow
    c.rect(21, 27, 23, 29, P["glass"][5])
    c.hline(21, 23, 27, P["glass"][6])
    c.set(21, 27, P["white"][6])
    # 2) Sorted yellow & blue test blocks at front-right (x=17..18, x=25..26)
    c.rect(17, 28, 18, 29, P["yellow"][4])
    c.set(17, 28, P["yellow"][5])
    c.rect(25, 28, 26, 29, P["blue"][4])
    c.set(25, 28, P["blue"][5])

    # Yellow/Red Emergency Stop mushroom button at front-left corner (x=4..7, y=28..31)
    c.rect(4, 29, 7, 31, P["yellow"][4])
    c.rect(5, 28, 6, 30, P["red"][3])
    c.set(5, 28, P["red"][5])

    # --- Articulated 6-Axis Orange & White Robotic Arm (y=3..28) ---
    # 1) Base rotary pedestal mounted on left-center of grid (x=7..14, y=22..28)
    c.ellipse(10.5, 27.2, 4.4, 2.0, P["kuro"][0])
    c.ellipse(10.5, 26.2, 3.6, 1.6, P["steel"][3])
    c.rect(8, 22, 13, 26, P["kuro"][2])
    c.vline(9, 22, 26, P["kuro"][4])
    c.hline(8, 13, 22, P["steel"][5])

    # 2) Axis-2 Shoulder housing (x=7..14, y=16..21) in vibrant robotics orange
    c.frame(7, 16, 14, 21, P["orange"][0])
    c.rect(8, 17, 13, 21, P["orange"][3])
    c.vline(8, 17, 20, P["orange"][5])
    c.vline(9, 17, 20, P["orange"][4])
    c.rect(9, 18, 12, 20, P["kuro"][1])
    c.set(10, 18, P["steel"][5])

    # 3) Lower Arm Link rising up-left to elbow (x=6..12, y=8..16)
    for step in range(9):
        ly = 16 - step
        lx = 9 - (step // 4)
        c.hline(lx - 1, lx + 2, ly, P["orange"][3])
        c.set(lx - 1, ly, P["orange"][0])
        c.set(lx, ly, P["orange"][5])
        c.set(lx + 1, ly, P["white"][5] if 2 <= step <= 6 else P["orange"][4])
        c.set(lx + 3, ly, P["orange"][1])

    # 4) Axis-3 Elbow joint & upper servo motor housing (x=5..14, y=4..9)
    c.frame(7, 4, 14, 9, P["orange"][0])
    c.rect(8, 5, 13, 8, P["orange"][4])
    c.hline(8, 13, 5, P["orange"][5])
    c.rect(9, 6, 11, 8, P["kuro"][1])
    c.set(9, 6, P["steel"][5])
    c.rect(5, 5, 7, 8, P["white"][4])
    c.vline(5, 5, 8, P["coolwhite"][1])
    c.set(6, 5, P["white"][6])

    # 5) Forearm Link extending right & slightly down to wrist (x=14..22, y=6..13)
    for dx in range(9):
        fx = 14 + dx
        fy = 6 + (dx // 2)
        c.vline(fx, fy, fy + 3, P["orange"][3])
        c.set(fx, fy, P["orange"][5])
        c.set(fx, fy + 1, P["white"][6] if 2 <= dx <= 6 else P["orange"][4])
        c.set(fx, fy + 3, P["orange"][0])

    # Black encoder harness loop
    c.line(6, 13, 5, 9, P["kuro"][1])
    c.line(12, 4, 17, 6, P["kuro"][1])

    # 6) Axis-4/5/6 Wrist & Parallel Servo Gripper hovering over cyan cube (x=19..25, y=11..22)
    c.frame(20, 11, 24, 16, P["kuro"][1])
    c.rect(21, 12, 23, 15, P["white"][5])
    c.set(21, 12, P["white"][6])
    c.hline(20, 24, 16, P["orange"][4])
    c.rect(19, 17, 25, 18, P["kuro"][2])
    c.hline(20, 24, 17, P["steel"][5])
    c.set(22, 17, P["green"][5])
    # Twin parallel metal gripper fingers
    c.vline(20, 19, 22, P["steel"][5])
    c.vline(19, 19, 21, P["kuro"][1])
    c.vline(24, 19, 22, P["steel"][4])
    c.vline(25, 19, 21, P["kuro"][1])

    return c.save("mo2k-c09-robot-arm-cell")


# ---------------------------------------------------------------------------
# 3. mo2k-c09-comp-lab-row3 (4x2 = 64x32, Class B)
# School computer-lab row with 3 slim desktop monitors showing code/diagrams,
# keyboards, headsets, and blue chairs
# ---------------------------------------------------------------------------
def make_comp_lab_row3() -> Path:
    c = Canvas(64, 32)
    c.ground_shadow(2, 29, 62, 31)

    # --- Long 3-Station Computer-Lab Desk (x=2..61, strictly vertical sides) ---
    c.rect(2, 19, 4, 29, P["steel"][1])
    c.vline(3, 20, 28, P["steel"][3])
    c.rect(59, 19, 61, 29, P["steel"][1])
    c.vline(60, 20, 28, P["steel"][3])
    # Modesty back panel & under-desk PC mini-towers
    c.rect(5, 20, 58, 25, P["kuro"][1])
    for tx in (17, 36, 54):
        c.frame(tx, 21, tx + 4, 28, P["kuro"][0])
        c.rect(tx + 1, 22, tx + 3, 27, P["kuro"][2])
        c.set(tx + 2, 23, P["glass"][5])
        c.set(tx + 2, 25, P["steel"][4])

    # Deep 7px laminate tabletop (y=11..17), front edge y=18, eave shadow y=19
    c.frame(2, 11, 61, 18, P["coolwhite"][1])
    c.rect(3, 12, 60, 17, P["coolwhite"][4])
    c.hline(3, 60, 12, P["white"][6])
    c.hline(3, 60, 18, P["white"][6])
    c.hline(2, 61, 19, P["coolwhite"][0])
    for gx in (19, 38, 57):
        c.set(gx, 13, P["kuro"][2])

    # --- 3 Slim Flatscreen LCD Monitors (Class B: 1px thin top bezel, NO thick CRT roof!) ---
    stations = [6, 25, 44]
    for idx, sx in enumerate(stations):
        c.rect(sx + 4, 13, sx + 8, 14, P["kuro"][3])
        c.rect(sx + 5, 11, sx + 7, 13, P["kuro"][2])
        c.frame(sx, 2, sx + 12, 11, P["kuro"][1])
        c.hline(sx + 1, sx + 11, 2, P["kuro"][4])
        c.set(sx + 11, 11, P["green"][5])

        if idx == 0:
            c.rect(sx + 1, 3, sx + 11, 10, P["navy"][0])
            c.vline(sx + 2, 3, 10, P["navy"][1])
            c.hline(sx + 4, sx + 9, 4, P["pink"][4])
            c.hline(sx + 5, sx + 10, 5, P["glass"][5])
            c.hline(sx + 5, sx + 8, 6, P["green"][5])
            c.hline(sx + 4, sx + 9, 8, P["orange"][4])
            c.hline(sx + 5, sx + 10, 9, P["white"][5])
        elif idx == 1:
            c.rect(sx + 1, 3, sx + 11, 10, P["glass"][2])
            c.hline(sx + 1, sx + 11, 3, P["white"][5])
            c.rect(sx + 2, 5, sx + 5, 7, P["glass"][6])
            c.rect(sx + 7, 7, sx + 10, 9, P["yellow"][4])
            c.line(sx + 5, 6, sx + 7, 8, P["white"][6])
        else:
            c.rect(sx + 1, 3, sx + 11, 10, P["teal"][0])
            c.hline(sx + 2, sx + 7, 4, P["teal"][5])
            c.hline(sx + 2, sx + 9, 5, P["green"][4])
            for wx, wy in ((2, 9), (4, 8), (6, 7), (8, 9), (10, 6)):
                c.set(sx + wx, wy, P["yellow"][5])
            c.hline(sx + 2, sx + 10, 9, P["teal"][3])

        # Compact keyboard + mousepad & mouse on desk (y=15..17)
        c.rect(sx + 1, 15, sx + 8, 17, P["kuro"][2])
        c.hline(sx + 2, sx + 7, 16, P["kuro"][5])
        c.rect(sx + 10, 15, sx + 12, 17, P["blue"][3])
        c.set(sx + 11, 16, P["white"][5])

    # Clear U-shaped Over-Ear Lab Headsets on left & middle-right desk!
    for hx in (3, 40):
        c.hline(hx, hx + 2, 14, P["kuro"][1])  # headband arch
        c.set(hx, 15, P["orange"][4])          # left earcup cushion
        c.set(hx + 2, 15, P["orange"][4])      # right earcup cushion
        c.set(hx, 16, P["kuro"][2])
        c.set(hx + 2, 16, P["kuro"][2])

    # --- 3 Ergonomic Molded Blue School Computer Chairs overlapping front desk lip (y=18..30) ---
    for sx in stations:
        cx0, cx1 = sx + 1, sx + 10  # width 10px
        # 5-star caster wheel base & gas lift cylinder
        c.hline(cx0 + 1, cx1 - 1, 29, P["kuro"][2])
        for wx in (cx0 + 1, cx0 + 4, cx1 - 1):
            c.set(wx, 30, P["kuro"][0])
        c.rect(cx0 + 4, 25, cx0 + 5, 29, P["kuro"][1])
        # Cushioned blue seat base peeking out around backrest (y=22..26)
        c.rect(cx0, 22, cx1, 25, P["blue"][2])
        c.vline(cx0, 20, 24, P["kuro"][1])      # left armrest
        c.vline(cx1, 20, 24, P["kuro"][1])      # right armrest
        # Rounded ergonomic blue backrest overlapping desk edge at y=18..24
        c.hline(cx0 + 2, cx1 - 2, 18, P["navy"][0])
        c.hline(cx0 + 2, cx1 - 2, 19, P["blue"][5])  # top backrest thickness highlight!
        c.rect(cx0 + 2, 20, cx1 - 2, 24, P["blue"][4])
        c.vline(cx0 + 1, 19, 24, P["navy"][0])
        c.vline(cx1 - 1, 19, 24, P["navy"][0])
        c.hline(cx0 + 2, cx1 - 2, 24, P["blue"][2])
        c.hline(cx0 + 1, cx1 - 1, 25, P["navy"][0])

    return c.save("mo2k-c09-comp-lab-row3")


# ---------------------------------------------------------------------------
# 4. mo2k-c09-laser-cutter-lab (3x2 = 48x32, Class A)
# Enclosed white-and-orange university FabLab desktop laser cutter with
# clear top lid revealing plywood sheet inside
# ---------------------------------------------------------------------------
def make_laser_cutter_lab() -> Path:
    c = Canvas(48, 32)
    c.ground_shadow(2, 29, 46, 31)

    c.frame(2, 3, 45, 29, P["kuro"][1])

    # --- 1) Top Deck (y=3..11, 9px deep Class A parallel rectangular top plane) ---
    c.rect(3, 4, 44, 11, P["white"][5])
    c.hline(3, 44, 3, P["coolwhite"][1])
    c.hline(3, 44, 4, P["white"][6])

    # Orange Hinged Safety Lid Frame (x=5..34, y=4..11)
    c.frame(5, 4, 34, 11, P["orange"][1])
    c.rect(6, 5, 33, 10, P["orange"][4])
    c.hline(6, 33, 4, P["orange"][5])

    # Clear Tinted Acrylic Lid Window (x=7..32, y=5..10) showing honeycomb bed & plywood!
    c.rect(7, 5, 32, 10, P["kuro"][1])
    for hx in range(8, 32, 2):
        c.set(hx, 5, P["kuro"][2])
        c.set(hx + 1, 10, P["kuro"][2])
    # Birch Plywood Sheet inside bed (x=10..29, y=6..9)
    c.rect(10, 6, 29, 9, P["cedar"][5])
    c.hline(10, 29, 6, P["cream"][5])
    # Clean laser-cut dark nested part outlines etched into birch plywood
    c.frame(12, 7, 15, 9, P["wood"][1])
    c.frame(17, 7, 20, 9, P["wood"][1])
    c.hline(21, 23, 8, P["wood"][0])      # active cut kerf path!
    # Aluminum X-axis gantry rail spanning across y=7 + moving red laser carriage at x=23
    c.hline(7, 32, 7, P["steel"][5])
    c.rect(22, 6, 24, 7, P["red"][3])
    c.set(23, 6, P["red"][5])
    c.set(23, 8, P["white"][6])           # intense pinpoint laser focus!
    c.set(24, 8, P["yellow"][5])          # spark/ember halo
    c.set(23, 9, P["orange"][4])
    # Subtle glass reflection glint on clear acrylic cover
    c.line(8, 9, 11, 6, P["glass"][6])
    c.line(28, 10, 31, 7, P["glass"][5])

    # Right Top Control Console (x=36..43, y=5..10)
    c.rect(36, 5, 43, 10, P["coolwhite"][3])
    c.rect(37, 5, 42, 7, P["glass"][1])
    c.hline(38, 41, 6, P["glass"][5])
    c.set(37, 9, P["white"][6])
    c.set(39, 9, P["green"][4])
    c.rect(41, 8, 42, 9, P["red"][3])
    c.set(41, 8, P["yellow"][4])

    # --- 2) Crisp 1px Front Bevel Edge & 1px Eave Shadow (y=12..13) ---
    c.hline(3, 44, 12, P["white"][6])
    c.hline(5, 34, 12, P["orange"][5])
    c.hline(3, 44, 13, P["coolwhite"][0])

    # --- 3) Vertical Front Enclosure & FabLab Exhaust Base (y=14..29) ---
    c.rect(3, 14, 44, 21, P["white"][4])
    c.vline(3, 14, 28, P["white"][5])
    c.vline(44, 14, 28, P["coolwhite"][2])
    # Orange front pass-through door & recessed handle (x=5..34, y=15..19)
    c.frame(5, 15, 34, 19, P["orange"][1])
    c.rect(6, 16, 33, 18, P["orange"][3])
    c.hline(6, 33, 16, P["orange"][4])
    c.hline(15, 24, 17, P["kuro"][1])
    c.hline(15, 24, 18, P["steel"][4])
    # Yellow laser hazard warning sticker
    c.rect(8, 16, 9, 17, P["yellow"][4])
    c.set(8, 17, P["kuro"][1])
    # Right front air-assist pressure gauge & key switch (x=37..42, y=15..19)
    c.rect(37, 15, 42, 19, P["coolwhite"][2])
    c.rect(38, 16, 40, 18, P["white"][6])
    c.set(39, 17, P["red"][3])
    c.set(41, 16, P["blue"][4])

    c.hline(3, 44, 21, P["coolwhite"][1])

    # Lower Fume-Extractor & Material Storage Base Cabinet (y=22..28)
    c.rect(3, 22, 44, 28, P["coolwhite"][3])
    c.frame(6, 23, 21, 27, P["kuro"][2])
    for ly in (24, 26):
        c.hline(7, 20, ly, P["kuro"][1])
        c.hline(7, 20, ly + 1, P["coolwhite"][4])
    # Right material cubby shelf holding stacked birch plywood sheets (x=24..42, y=23..27)
    c.rect(24, 23, 42, 27, P["kuro"][1])
    c.hline(24, 42, 23, P["kuro"][0])
    c.hline(25, 40, 25, P["cedar"][5])
    c.hline(25, 41, 26, P["cream"][4])
    c.hline(25, 39, 27, P["cedar"][4])

    # Locking caster feet
    c.rect(4, 29, 7, 30, P["kuro"][1])
    c.rect(40, 29, 43, 30, P["kuro"][1])
    c.set(5, 29, P["orange"][3])
    c.set(41, 29, P["orange"][3])

    return c.save("mo2k-c09-laser-cutter-lab")


# ---------------------------------------------------------------------------
# 5. mo2k-c09-parts-drawer-wall (2x3 = 32x48, Class A)
# Tall blue-steel engineering lab cabinet with dozens of tiny translucent
# component drawers for resistors, LEDs, and ICs
# ---------------------------------------------------------------------------
def make_parts_drawer_wall() -> Path:
    c = Canvas(32, 48)
    c.ground_shadow(2, 45, 30, 47)

    c.frame(2, 2, 29, 45, P["navy"][0])

    # --- 1) Class A Top Plane (y=2..8, 7px deep parallel rectangular top!) ---
    c.rect(3, 3, 28, 7, P["blue"][3])
    # Subtle warm top-left metallic sheen & panel seam on top plane
    c.rect(3, 3, 16, 5, P["blue"][4])
    c.hline(3, 28, 3, P["blue"][4])
    c.vline(15, 3, 7, P["blue"][2])
    # Yellow digital multimeter & leads resting on top-left (x=5..12, y=4..6)
    c.rect(5, 4, 9, 6, P["yellow"][4])
    c.hline(5, 9, 4, P["yellow"][5])
    c.rect(6, 4, 8, 5, P["glass"][5])
    c.set(10, 5, P["red"][3])
    c.set(11, 6, P["kuro"][1])
    # Parts sorting tray on top-right (x=18..25, y=4..6)
    c.rect(18, 4, 25, 6, P["coolwhite"][4])
    c.hline(18, 25, 4, P["white"][5])
    c.set(20, 5, P["red"][4])
    c.set(23, 5, P["green"][4])

    # Crisp 1px front top edge (y=8) + 1px under-eave shadow (y=9)
    c.hline(3, 28, 8, P["blue"][5])
    c.hline(3, 28, 9, P["blue"][0])

    # --- 2) Vertical Front Steel Frame & 30 Small + 2 Large Translucent Drawers ---
    c.rect(3, 10, 28, 42, P["blue"][1])
    c.vline(3, 10, 42, P["blue"][3])
    c.vline(28, 10, 42, P["blue"][2])

    cols = [(4, 6), (8, 10), (12, 14), (17, 19), (21, 23), (25, 27)]
    c.vline(15, 10, 42, P["blue"][2])
    c.vline(16, 10, 42, P["navy"][0])

    part_colors = [
        P["red"][4],
        P["yellow"][4],
        P["green"][4],
        P["orange"][4],
        P["kuro"][1],
        P["blue"][4],
        P["teal"][4],
        P["steel"][5],
    ]

    for row in range(5):
        ry = 11 + row * 5
        c.hline(4, 27, ry + 4, P["blue"][2])
        for c_idx, (x0, x1) in enumerate(cols):
            pulled = (row == 1 and c_idx == 2) or (row == 3 and c_idx == 4)
            c.hline(x0, x1, ry, P["white"][6] if pulled else P["cream"][5])
            c.set(x0 + 1, ry, P["kuro"][3])
            c.rect(x0, ry + 1, x1, ry + 3, P["glass"][5] if pulled else P["glass"][4])
            pcol = part_colors[(row * 5 + c_idx * 3) % len(part_colors)]
            c.set(x0, ry + 2, pcol)
            c.set(x0 + 1, ry + 3, pcol)
            c.set(x1, ry + 3, P["glass"][2])
            c.set(x0 + 1, ry + 1, P["white"][5])
            if pulled:
                c.hline(x0, x1, ry + 4, P["navy"][0])

    # Bottom row (y=36..41): 2 larger double-width translucent bins for motors/wire spools
    for bx0, bx1, spool_a, spool_b in (
        (4, 14, P["red"][3], P["yellow"][4]),
        (17, 27, P["green"][3], P["orange"][4]),
    ):
        c.hline(bx0, bx1, 36, P["white"][5])
        c.hline(bx0 + 3, bx1 - 3, 36, P["kuro"][3])
        c.rect(bx0, 37, bx1, 41, P["glass"][3])
        c.hline(bx0 + 2, bx1 - 2, 38, P["white"][5])
        c.rect(bx0 + 1, 39, bx0 + 3, 40, spool_a)
        c.rect(bx1 - 3, 39, bx1 - 1, 40, spool_b)
        c.hline(bx0, bx1, 41, P["glass"][1])

    c.rect(3, 43, 28, 44, P["navy"][1])
    c.hline(3, 28, 43, P["blue"][2])

    return c.save("mo2k-c09-parts-drawer-wall")


# ---------------------------------------------------------------------------
# 6. mo2k-c09-charging-cart-tab (2x2 = 32x32, Class A)
# Rolling white school IT charging cart with ventilated front slots and
# green charging-status LEDs for 20 tablets
# ---------------------------------------------------------------------------
def make_charging_cart_tab() -> Path:
    c = Canvas(32, 32)
    c.ground_shadow(3, 29, 29, 31)

    for wx in (5, 24):
        c.rect(wx, 28, wx + 2, 30, P["kuro"][1])
        c.set(wx + 1, 29, P["steel"][4])
        c.set(wx, 28, P["blue"][3])

    c.frame(3, 2, 28, 27, P["coolwhite"][0])

    # --- 1) Class A Top Work Deck (y=2..8, 7px deep parallel rectangular top!) ---
    c.rect(4, 3, 27, 7, P["white"][5])
    c.hline(4, 27, 3, P["white"][6])
    c.rect(7, 4, 24, 6, P["kuro"][2])
    c.hline(8, 23, 5, P["kuro"][3])
    c.vline(5, 4, 6, P["coolwhite"][1])
    c.vline(26, 4, 6, P["coolwhite"][1])
    c.rect(20, 4, 23, 5, P["white"][6])
    c.set(21, 4, P["blue"][4])

    c.hline(4, 27, 8, P["white"][6])
    c.hline(4, 27, 9, P["coolwhite"][0])

    # --- 2) Front Vertical Cart Body (y=10..27) ---
    c.rect(4, 10, 27, 26, P["white"][4])
    c.vline(4, 10, 26, P["white"][6])
    c.vline(27, 10, 26, P["coolwhite"][2])
    # Door hinge knuckles on left & right stiles
    for hy in (14, 22):
        c.set(4, hy, P["steel"][3])
        c.set(27, hy, P["steel"][3])

    # Smart LED Charging Status Bar across top of front face (x=5..26, y=10..11)
    c.rect(5, 10, 26, 11, P["kuro"][1])
    c.set(6, 10, P["yellow"][5])  # lightning/power icon pixel
    c.set(6, 11, P["yellow"][4])
    for lx in range(8, 25):
        if lx in (13, 21):
            c.set(lx, 10, P["orange"][4])
        elif lx % 2 == 0:
            c.set(lx, 10, P["green"][5])
            c.set(lx, 11, P["green"][4])
        else:
            c.set(lx, 11, P["green"][5])

    # Double Ventilated Inspection Doors showing 20 Tablets (2 tiers x 10 vertical slots)
    c.frame(5, 12, 15, 25, P["coolwhite"][1])
    c.frame(16, 12, 26, 25, P["coolwhite"][1])
    for dx0, dx1 in ((6, 14), (17, 25)):
        c.rect(dx0, 13, dx1, 17, P["kuro"][1])
        c.hline(dx0, dx1, 18, P["steel"][4])
        c.rect(dx0, 19, dx1, 23, P["kuro"][1])
        tablet_tones = [P["glass"][5], P["white"][5], P["steel"][5], P["blue"][4], P["glass"][6]]
        for idx, tx in enumerate(range(dx0, dx1 + 1, 2)):
            tcol = tablet_tones[idx % len(tablet_tones)]
            c.vline(tx, 14, 17, tcol)
            c.vline(tx, 20, 23, tablet_tones[(idx + 2) % len(tablet_tones)])
        for vx in range(dx0 + 1, dx1, 2):
            c.set(vx, 24, P["coolwhite"][0])

    # Center chrome key-lock T-handle
    c.rect(15, 17, 16, 19, P["steel"][5])
    c.set(15, 17, P["white"][6])

    c.hline(3, 28, 26, P["kuro"][3])
    c.hline(3, 28, 27, P["kuro"][1])

    return c.save("mo2k-c09-charging-cart-tab")


# ---------------------------------------------------------------------------
# 7. mo2k-c09-telescope-astro (2x3 = 32x48, Class C)
# Classic white-tube astronomical refractor telescope mounted on a sturdy
# wooden/steel equatorial tripod
# ---------------------------------------------------------------------------
def make_telescope_astro() -> Path:
    c = Canvas(32, 48)
    c.ground_shadow(4, 43, 27, 46)
    c.ground_shadow(12, 40, 20, 43)

    # --- 1) Class C Sturdy Mahogany/Cedar Tripod with 3/4 Depth Offset (y=25..45) ---
    c.vline(15, 26, 40, P["wood"][1])
    c.vline(16, 26, 40, P["wood"][3])
    c.vline(17, 26, 40, P["wood"][0])
    c.hline(15, 17, 40, P["kuro"][1])

    # Central steel eyepiece accessory tray (x=11..20, y=34..36)
    c.line(8, 35, 15, 35, P["steel"][2])
    c.line(17, 35, 23, 35, P["steel"][2])
    c.rect(12, 34, 19, 36, P["steel"][3])
    c.hline(12, 19, 34, P["steel"][5])
    c.set(14, 33, P["kuro"][2])
    c.set(17, 33, P["steel"][6])

    # Front-left wooden tripod leg
    for step in range(20):
        ly = 26 + step
        lx = 13 - (step * 8) // 19
        c.set(lx - 1, ly, P["wood"][1])
        c.set(lx, ly, P["cedar"][5])
        c.set(lx + 1, ly, P["cedar"][3])
        c.set(lx + 2, ly, P["wood"][1])
    c.rect(4, 44, 6, 45, P["kuro"][1])

    # Front-right wooden tripod leg
    for step in range(20):
        ly = 26 + step
        lx = 18 + (step * 8) // 19
        c.set(lx - 1, ly, P["wood"][1])
        c.set(lx, ly, P["cedar"][4])
        c.set(lx + 1, ly, P["wood"][3])
        c.set(lx + 2, ly, P["wood"][0])
    c.rect(25, 44, 27, 45, P["kuro"][1])

    # Tripod hub & azimuth base
    c.rect(12, 24, 19, 26, P["kuro"][2])
    c.hline(12, 19, 24, P["steel"][5])

    # --- 2) German Equatorial Mount (GEM) & Counterweight (y=16..27) ---
    c.line(14, 20, 7, 27, P["steel"][4])
    c.line(14, 21, 8, 27, P["steel"][1])
    c.rect(7, 23, 10, 26, P["kuro"][2])
    c.frame(7, 23, 10, 26, P["kuro"][0])
    c.set(8, 24, P["steel"][4])
    c.set(7, 24, P["yellow"][4])

    c.frame(13, 16, 19, 23, P["kuro"][0])
    c.rect(14, 17, 18, 22, P["kuro"][3])
    c.hline(14, 18, 17, P["steel"][5])
    c.set(19, 20, P["yellow"][4])

    # --- 3) Classic Glossy White Refractor Optical Tube (angled up-left, x=3..29) ---
    tube_bounds: dict[int, tuple[int, int]] = {}
    for tx in range(5, 25):
        cy = 6.0 + (tx - 5) * 0.5
        rad = 3.3 if tx <= 9 else 2.5
        y_top = int(round(cy - rad))
        y_bot = int(round(cy + rad))
        tube_bounds[tx] = (y_top, y_bot)
        for ty in range(y_top, y_bot + 1):
            rel = (ty - cy) / rad
            if ty == y_top or ty == y_bot:
                c.set(tx, ty, P["coolwhite"][0])
            elif rel < -0.35:
                c.set(tx, ty, P["white"][6])
            elif rel < 0.25:
                c.set(tx, ty, P["white"][5])
            else:
                c.set(tx, ty, P["coolwhite"][3])

    # Dew-shield navy trim band at tx=10
    for ty in range(tube_bounds[10][0] + 1, tube_bounds[10][1]):
        c.set(10, ty, P["navy"][2])

    # Front Multi-Coated Objective Lens Ellipse (x=3..6, y=3..9)
    c.ellipse(4.8, 6.0, 2.0, 3.2, P["kuro"][1])
    c.ellipse(5.0, 6.0, 1.4, 2.4, P["glass"][2])
    c.set(4, 5, P["glass"][5])
    c.set(5, 4, P["white"][6])
    c.set(5, 7, P["glass"][4])

    # Twin Dark Mounting Rings clamped strictly within tube bounds at x=14 and x=18
    for rx in (14, 18):
        yt, yb = tube_bounds[rx]
        c.vline(rx, yt, yb, P["kuro"][1])
        c.set(rx, yt + 1, P["steel"][4])

    # Parallel Mini White Finder Scope above main tube (x=15..22)
    c.vline(16, 8, tube_bounds[16][0], P["kuro"][1])
    c.vline(20, 10, tube_bounds[20][0], P["kuro"][1])
    for fx in range(15, 23):
        fcy = 6 + (fx - 15) // 2
        c.set(fx, fcy - 1, P["coolwhite"][1])
        c.set(fx, fcy, P["white"][6])
        c.set(fx, fcy + 1, P["kuro"][1])
    c.set(14, 6, P["glass"][4])

    # Tail Focuser, Brass Focus Knobs & 90-deg Star Diagonal Eyepiece (x=24..29)
    c.rect(24, 15, 27, 18, P["kuro"][2])
    c.hline(25, 27, 16, P["steel"][5])
    c.rect(24, 18, 25, 19, P["yellow"][4])
    c.rect(27, 15, 29, 17, P["kuro"][1])
    c.rect(27, 12, 29, 14, P["kuro"][2])
    c.hline(27, 29, 12, P["steel"][5])
    c.set(28, 12, P["glass"][5])

    return c.save("mo2k-c09-telescope-astro")


# ---------------------------------------------------------------------------
# 8. mo2k-c09-solar-system-orr (2x2 = 32x32, Class A)
# Wooden science-room display pedestal holding a brass solar-system orrery
# model and glowing earth globe
# ---------------------------------------------------------------------------
def make_solar_system_orr() -> Path:
    c = Canvas(32, 32)
    c.ground_shadow(2, 29, 30, 31)

    # --- 1) Class A Wooden Science Display Pedestal (x=2..29, y=13..29) ---
    # Strictly vertical outer walls, 6px deep parallel top deck (y=13..18)!
    c.frame(2, 13, 29, 29, P["wood"][0])
    c.rect(3, 14, 28, 18, P["cedar"][4])
    c.hline(3, 28, 13, P["wood"][2])
    c.hline(3, 28, 14, P["cedar"][5])
    c.vline(3, 14, 18, P["cedar"][5])
    # Dark navy velvet astronomical display mat inlaid on top deck (x=5..26, y=15..17)
    c.rect(5, 15, 26, 17, P["navy"][0])
    c.hline(5, 26, 15, P["navy"][1])
    # Crisp 1px front wood lip (y=19) + 1px under-lip eave shadow (y=20)
    c.hline(3, 28, 19, P["cedar"][6])
    c.hline(3, 28, 20, P["wood"][0])

    # Vertical front oak cabinet panels (y=21..29)
    c.rect(3, 21, 28, 28, P["wood"][4])
    c.vline(3, 21, 28, P["wood"][5])
    c.vline(28, 21, 28, P["wood"][2])
    for px0, px1 in ((5, 14), (17, 26)):
        c.frame(px0, 22, px1, 26, P["wood"][2])
        c.rect(px0 + 1, 23, px1 - 1, 25, P["wood"][3])
        c.hline(px0 + 1, px1 - 1, 26, P["wood"][5])
    # Polished brass museum plaque centered on front cabinet (x=13..18, y=21..23)
    c.rect(13, 21, 18, 23, P["yellow"][4])
    c.hline(14, 17, 22, P["yellow"][1])
    c.hline(3, 28, 28, P["wood"][1])
    c.hline(2, 29, 29, P["darkwood"][1])

    # --- 2) Left: Delicate Brass Mechanical Solar-System Orrery (x=3..18, y=3..17) ---
    # Stepped brass gear pedestal on dark-navy velvet top mat (cx=11, y=14..17)
    c.hline(8, 14, 16, P["yellow"][3])
    c.hline(9, 13, 15, P["yellow"][5])
    # Single airy 3/4 foreshortened outer brass orbit ring (rx=7.0, ry=2.8 around cx=11, cy=10)
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        ox = int(round(11.0 + 7.0 * math.cos(rad)))
        oy = int(round(10.0 + 2.8 * math.sin(rad)))
        # Back arc darker antique brass, front arc brighter gold
        c.set(ox, oy, P["yellow"][3] if oy >= 10 else P["yellow"][1])

    # Central vertical brass spindle & 3 clean radial planet arms
    c.vline(11, 7, 15, P["yellow"][4])
    c.line(11, 12, 5, 10, P["yellow"][2])
    c.line(11, 12, 15, 12, P["yellow"][3])
    c.line(11, 10, 17, 6, P["yellow"][2])

    # Central Glowing Golden Sun Sphere (x=9..13, y=3..7)
    c.ellipse(11.0, 5.0, 2.2, 2.2, P["orange"][3])
    c.rect(10, 4, 12, 6, P["yellow"][4])
    c.rect(10, 4, 11, 5, P["yellow"][5])
    c.set(10, 4, P["white"][6])

    # Distinct Jewel-Like Orbiting Planets!
    c.set(8, 8, P["cream"][5])             # Mercury (top-left inner)
    c.rect(4, 9, 5, 10, P["red"][3])       # Red Mars (far left arm)
    c.set(4, 9, P["red"][5])
    c.rect(15, 11, 16, 12, P["blue"][4])   # Blue-green Earth (front-right arm)
    c.set(15, 11, P["green"][5])
    c.set(17, 10, P["white"][6])           # Tiny silver Moon
    # Ringed Golden Saturn (upper-right arm, x=16..18, y=5..6)
    c.line(15, 7, 19, 5, P["cream"][4])
    c.rect(16, 5, 17, 6, P["yellow"][4])
    c.set(16, 5, P["yellow"][5])

    # --- 3) Right: Illuminated Classroom Earth Globe (x=20..28, y=4..17) ---
    c.hline(22, 26, 16, P["yellow"][3])
    c.hline(23, 25, 15, P["yellow"][5])
    c.set(24, 14, P["yellow"][4])
    for my in range(5, 15):
        mx = 27 if 7 <= my <= 12 else 26
        c.set(mx, my, P["yellow"][3])
    c.set(24, 4, P["yellow"][4])

    c.ellipse(23.5, 9.0, 3.6, 3.6, P["blue"][2])
    c.ellipse(23.3, 8.8, 3.0, 3.0, P["glass"][4])
    c.ellipse(22.8, 8.2, 2.0, 2.0, P["glass"][5])
    for gx, gy in ((22, 7), (23, 7), (22, 8), (24, 9), (25, 9), (24, 10), (21, 10)):
        c.set(gx, gy, P["green"][4])
    c.set(22, 7, P["green"][5])
    c.set(21, 7, P["white"][6])

    return c.save("mo2k-c09-solar-system-orr")


# ---------------------------------------------------------------------------
# 9. mo2k-c09-wind-tunnel-mini (2x2 = 32x32, Class C)
# Physics lab table holding a gleaming silver Van de Graaff static generator
# sphere beside a Newton's cradle and prism
# ---------------------------------------------------------------------------
def make_wind_tunnel_mini() -> Path:
    c = Canvas(32, 32)
    c.ground_shadow(2, 28, 30, 31)

    # --- 1) Class C Open-Frame Physics Lab Table (x=2..29, y=14..30) ---
    c.rect(5, 21, 6, 27, P["steel"][1])
    c.rect(25, 21, 26, 27, P["steel"][1])
    c.hline(6, 25, 25, P["steel"][2])

    for lx in (2, 27):
        c.rect(lx, 21, lx + 2, 30, P["steel"][2])
        c.vline(lx + 1, 21, 29, P["steel"][4])
        c.hline(lx, lx + 2, 30, P["kuro"][1])

    c.frame(2, 14, 29, 20, P["kuro"][0])
    c.rect(3, 15, 28, 19, P["kuro"][2])
    c.hline(3, 28, 15, P["kuro"][3])
    c.hline(3, 28, 20, P["steel"][4])
    c.hline(2, 29, 21, P["kuro"][1])

    # --- 2) Left: Gleaming Silver Van de Graaff Static Generator (x=4..15, y=1..18) ---
    c.frame(5, 15, 12, 18, P["navy"][0])
    c.rect(6, 16, 11, 17, P["blue"][3])
    c.hline(6, 11, 15, P["blue"][4])
    c.set(7, 17, P["red"][4])
    c.set(10, 17, P["yellow"][4])

    c.vline(7, 9, 14, P["glass"][5])
    c.vline(8, 9, 14, P["cream"][4])
    c.vline(9, 9, 14, P["cream"][2])
    c.vline(10, 9, 14, P["glass"][3])

    cx, cy, rad = 8.5, 5.0, 4.4
    for sy in range(1, 10):
        for sx in range(4, 14):
            dist = math.hypot(sx - cx, sy - cy)
            if dist <= rad:
                ldist = math.hypot(sx - (cx - 1.5), sy - (cy - 1.6))
                if dist > rad - 0.85:
                    c.set(sx, sy, P["steel"][1])
                elif ldist < 1.3:
                    c.set(sx, sy, P["white"][6])
                elif ldist < 2.3:
                    c.set(sx, sy, P["steel"][6])
                elif sy == 6 and 6 <= sx <= 11:
                    c.set(sx, sy, P["steel"][2])
                elif ldist < 3.5:
                    c.set(sx, sy, P["steel"][5])
                else:
                    c.set(sx, sy, P["steel"][3])

    # Grounding discharge wand sphere + cyan electric spark arc (x=13..15, y=4..17)
    c.vline(14, 8, 17, P["kuro"][1])
    c.hline(13, 15, 17, P["blue"][3])
    c.rect(13, 5, 15, 7, P["steel"][5])
    c.set(13, 5, P["white"][6])
    c.set(12, 4, P["glass"][6])
    c.set(13, 4, P["white"][6])

    # --- 3) Center: Crisp Airy Newton's Cradle Pendulum (x=16..23, y=9..18) ---
    c.rect(16, 16, 23, 18, P["wood"][2])
    c.hline(16, 23, 16, P["cedar"][4])
    # Slender chrome arch frame with clean dark interior gap
    c.hline(16, 23, 9, P["steel"][5])
    c.vline(16, 9, 16, P["steel"][3])
    c.vline(23, 9, 16, P["steel"][4])
    # Subtle dark suspension threads + gleaming chrome balls at y=14, plus swung-out ball at (22,12)!
    for bx in (18, 19, 20):
        c.vline(bx, 10, 13, P["kuro"][3])
        c.set(bx, 14, P["steel"][6] if bx != 18 else P["white"][6])
    c.line(21, 10, 22, 12, P["kuro"][4])
    c.set(22, 13, P["white"][6])

    # --- 4) Right: Optical Crystal Prism & Rainbow Spectrum Beam (x=24..28, y=13..19) ---
    c.set(24, 16, P["white"][5])
    c.set(25, 13, P["white"][6])
    c.hline(25, 26, 14, P["glass"][6])
    c.hline(24, 26, 15, P["glass"][5])
    c.hline(24, 27, 16, P["glass"][4])
    c.set(25, 15, P["white"][6])
    # Dispersed rainbow spectrum fanning onto right tabletop
    c.set(27, 15, P["red"][4])
    c.set(28, 15, P["orange"][4])
    c.set(27, 16, P["yellow"][5])
    c.set(28, 16, P["green"][5])
    c.set(27, 17, P["glass"][5])
    c.set(28, 18, P["blue"][4])

    return c.save("mo2k-c09-wind-tunnel-mini")


# ---------------------------------------------------------------------------
# 10. mo2k-c09-vr-dev-station (2x2 = 32x32, Class B)
# University digital-media lab stand displaying a VR headset on mannequin
# mount, twin controllers, and slim PC monitor
# ---------------------------------------------------------------------------
def make_vr_dev_station() -> Path:
    c = Canvas(32, 32)
    c.ground_shadow(2, 29, 30, 31)

    # --- 1) Class B Media-Lab Desk Pod (x=2..29, y=13..29, strictly vertical sides) ---
    c.frame(2, 13, 29, 29, P["coolwhite"][0])
    # Deep 6px matte-white tabletop (y=13..18), 1px crisp front edge (y=19), 1px eave shadow (y=20)
    c.rect(3, 14, 28, 18, P["white"][5])
    c.hline(3, 28, 13, P["coolwhite"][2])
    c.hline(3, 28, 14, P["white"][6])
    # Sleek charcoal desk mat across workspace (x=4..27, y=15..18) for razor-sharp controller contrast!
    c.rect(4, 15, 27, 18, P["kuro"][2])
    c.hline(4, 27, 15, P["kuro"][3])
    c.hline(3, 28, 19, P["white"][6])
    c.hline(3, 28, 20, P["coolwhite"][0])

    # Lower desk body (y=21..29):
    # Left bay (x=3..15): Dark kneehole housing a high-end VR GPU Tower PC (x=4..11, y=21..29)
    c.rect(3, 21, 15, 29, P["kuro"][0])
    c.frame(4, 21, 11, 29, P["kuro"][1])
    c.rect(5, 22, 10, 28, P["kuro"][2])
    c.vline(6, 22, 28, P["glass"][5])
    c.set(6, 23, P["teal"][5])
    c.set(6, 26, P["pink"][4])
    c.set(9, 22, P["white"][6])

    # Right bay (x=16..28, y=21..29): Clean white equipment storage drawers
    c.rect(16, 21, 28, 28, P["white"][4])
    c.vline(16, 21, 28, P["coolwhite"][1])
    c.hline(17, 27, 24, P["coolwhite"][1])
    c.hline(17, 27, 25, P["white"][5])
    c.hline(20, 24, 22, P["steel"][4])
    c.hline(20, 24, 27, P["steel"][4])

    # --- 2) Left-Back: Slim Widescreen 3D Engine Dev Monitor (Class B: 1px thin bezel!) ---
    c.rect(8, 14, 12, 15, P["kuro"][4])
    c.rect(9, 12, 11, 14, P["kuro"][2])
    c.frame(3, 2, 17, 12, P["kuro"][1])
    c.hline(4, 16, 2, P["kuro"][4])
    c.rect(4, 3, 16, 11, P["navy"][0])
    c.vline(6, 3, 11, P["kuro"][2])
    c.set(5, 4, P["orange"][4])
    c.set(5, 6, P["glass"][5])
    c.set(5, 8, P["green"][4])
    c.hline(7, 16, 9, P["navy"][2])
    c.hline(7, 16, 10, P["navy"][1])
    c.frame(9, 5, 13, 8, P["teal"][4])
    c.set(10, 6, P["white"][6])
    c.set(14, 5, P["orange"][4])
    c.set(11, 4, P["green"][5])

    # Compact dark wireless dev keyboard in front of monitor (x=5..11, y=16..17)
    c.rect(5, 16, 11, 17, P["kuro"][1])
    c.hline(6, 10, 16, P["kuro"][5])

    # --- 3) Right: VR Headset Mounted on Mannequin Bust Stand (x=19..27, y=4..15) ---
    c.rect(21, 14, 25, 15, P["steel"][4])
    c.vline(23, 12, 14, P["kuro"][3])
    # Sculpted dark-slate mannequin head form (x=21..25, y=4..12)
    c.rect(21, 5, 25, 12, P["kuro"][3])
    c.hline(22, 24, 4, P["kuro"][4])
    c.vline(21, 5, 11, P["kuro"][4])
    c.hline(22, 24, 12, P["kuro"][1])

    # Sleek White & Black VR HMD Visor strapped onto mannequin face (x=19..26, y=6..10)
    c.vline(23, 4, 6, P["white"][5])
    c.frame(19, 6, 26, 10, P["kuro"][1])
    c.rect(20, 7, 25, 9, P["white"][6])
    c.hline(20, 25, 8, P["kuro"][1])
    c.set(20, 7, P["glass"][6])  # glowing cyan VR status LED
    c.set(25, 7, P["glass"][5])
    c.vline(26, 7, 9, P["white"][4])

    # --- 4) Foreground Desk Mat: Twin White-Ring VR Motion Controllers! ---
    # Left controller (x=14..16, y=16..18) & Right controller (x=24..26, y=16..18)
    for cx0 in (14, 24):
        c.hline(cx0, cx0 + 2, 16, P["white"][6])  # crisp white tracking halo against dark mat!
        c.set(cx0, 17, P["white"][4])
        c.set(cx0 + 2, 17, P["white"][4])
        c.set(cx0 + 1, 17, P["glass"][5])         # cyan thumbstick LED
        c.set(cx0 + 1, 18, P["kuro"][0])          # dark ergonomic grip handle

    return c.save("mo2k-c09-vr-dev-station")


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder (preview_4x.png)
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c09-electronics-bench", "3x2 (48x32) Class B", make_electronics_bench),
    ("mo2k-c09-robot-arm-cell", "2x3 (32x48) Class C", make_robot_arm_cell),
    ("mo2k-c09-comp-lab-row3", "4x2 (64x32) Class B", make_comp_lab_row3),
    ("mo2k-c09-laser-cutter-lab", "3x2 (48x32) Class A", make_laser_cutter_lab),
    ("mo2k-c09-parts-drawer-wall", "2x3 (32x48) Class A", make_parts_drawer_wall),
    ("mo2k-c09-charging-cart-tab", "2x2 (32x32) Class A", make_charging_cart_tab),
    ("mo2k-c09-telescope-astro", "2x3 (32x48) Class C", make_telescope_astro),
    ("mo2k-c09-solar-system-orr", "2x2 (32x32) Class A", make_solar_system_orr),
    ("mo2k-c09-wind-tunnel-mini", "2x2 (32x32) Class C", make_wind_tunnel_mini),
    ("mo2k-c09-vr-dev-station", "2x2 (32x32) Class B", make_vr_dev_station),
]


def build_preview_4x(paths: list[tuple[str, str, Path]]) -> Path:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 290
    cell_h = 260
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c09_b05 (Electronics / Robotics / Computer Lab 10) [4x QA]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, meta, png_path) in enumerate(paths):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + pad + row * cell_h

        draw.rectangle(
            [cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6],
            fill=(42, 40, 56, 255),
            outline=(84, 76, 104, 255),
            width=1,
        )

        sp = Image.open(png_path).convert("RGBA")
        up_w, up_h = sp.width * scale, sp.height * scale
        up = sp.resize((up_w, up_h), Image.Resampling.NEAREST)

        gx0 = cx + (cell_w - up_w) // 2
        gy0 = cy + 20 + (188 - up_h) // 2
        for ty in range(sp.height // 16):
            for tx in range(sp.width // 16):
                checker = (52, 50, 68, 255) if (tx + ty) % 2 == 0 else (46, 44, 60, 255)
                bx0 = gx0 + tx * 16 * scale
                by0 = gy0 + ty * 16 * scale
                draw.rectangle([bx0, by0, bx0 + 16 * scale - 1, by0 + 16 * scale - 1], fill=checker)

        sheet.alpha_composite(up, (gx0, gy0))
        draw.rectangle([gx0 - 1, gy0 - 1, gx0 + up_w, gy0 + up_h], outline=(112, 106, 128, 255), width=1)

        short_id = item_id.replace("mo2k-c09-", "")
        draw.text((cx + 12, cy + cell_h - 44), short_id, fill=(252, 250, 244, 255), font=font)
        draw.text((cx + 12, cy + cell_h - 26), meta, fill=(160, 220, 160, 255), font=font)

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for item_id, meta, fn in ITEMS:
        out = fn()
        generated.append((item_id, meta, out))
    prev = build_preview_4x(generated)
    print(f"Generated {len(generated)} sprites into {PIECES_DIR}")
    print(f"Wrote 4x preview sheet: {prev}")


if __name__ == "__main__":
    main()
