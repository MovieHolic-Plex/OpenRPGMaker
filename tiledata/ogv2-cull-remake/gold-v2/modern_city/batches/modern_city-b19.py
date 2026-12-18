#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for micro-batch modern_city-b19 (10 items).

Every sprite is individually hand-crafted with bespoke 3/4 top-down orthographic
geometry, distinct non-boxy silhouettes, upper-left directional lighting, rich
material detail, and strict hunter-gate.json palette & binary alpha compliance.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
SPEC_PATH = Path(__file__).resolve().parent / "modern_city-b19.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b19_out"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[RGBA] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_ramps()


class Canvas:
    """Minimal pixel buffer (strictly binary alpha, zero shared box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            for x in range(xa, xb + 1):
                self.buf[y][x] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.buf[y][x] = c

    def span(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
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
        img = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [c for row in self.buf for c in row]
        img.putdata(flat)
        img.save(path)


# ---------------------------------------------------------------------------
# 1. mc-in-r10b-hosp-vitals-bank (32x32)
#    벽에 건 심전도·산소포화도 모니터 둘과 의료 가스 콘센트 줄.
# ---------------------------------------------------------------------------
def draw_hosp_vitals_bank() -> Canvas:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    gr = P["green"]
    fo = P["foliage"]
    tl = P["teal"]
    bl = P["blue"]
    or_ = P["orange"]
    rd = P["red"]

    # Articulated wall-mount arms & spine connecting monitors to headwall rail
    c.span(14, 7, 17, 19, steel[1])
    c.vline(15, 7, 19, steel[4])
    c.vline(16, 7, 19, steel[2])
    c.hline(7, 24, 17, kuro[0])  # wall drop shadow under monitors
    c.span(7, 17, 9, 19, steel[2])
    c.px(8, 18, steel[4])
    c.span(22, 17, 24, 19, steel[2])
    c.px(23, 18, steel[4])

    # --- Left Vitals Monitor (ECG + SpO2, x=2..14, y=2..16, Class B slim LCD) ---
    # Slim 2px Class B top housing + front bezel highlight
    c.hline(3, 13, 2, steel[1])
    c.hline(3, 13, 3, cw[3])
    c.hline(4, 9, 3, cw[4])
    c.hline(10, 12, 3, gr[5])  # green normal-status alarm beacon
    c.px(2, 3, steel[1])
    c.px(14, 3, steel[1])
    # Monitor outer bezel (y=4..16)
    c.span(2, 4, 14, 16, cw[3])
    c.hline(3, 13, 4, wh[6])
    c.vline(2, 4, 15, steel[1])
    c.vline(14, 4, 15, steel[0])
    c.vline(13, 5, 15, cw[2])
    c.hline(2, 14, 16, steel[0])
    c.hline(3, 13, 15, cw[2])
    # Soft-key buttons & trim knob on bottom bezel
    c.px(4, 15, bl[4])
    c.px(6, 15, steel[4])
    c.px(8, 15, steel[4])
    c.px(12, 15, wh[5])

    # Left dark LCD screen (x=3..12, y=5..14)
    c.span(3, 5, 12, 14, ink[0])
    c.hline(3, 12, 5, kuro[1])
    # Subtle graticule separator
    c.hline(3, 12, 10, kuro[1])
    # Green ECG QRS spike trace (y=6..9)
    c.px(3, 8, gr[3])
    c.px(4, 8, gr[4])
    c.px(5, 7, gr[4])
    c.px(6, 9, gr[3])
    c.px(7, 6, fo[6])  # R-wave peak!
    c.px(7, 7, gr[5])
    c.px(8, 9, gr[4])
    c.px(9, 8, gr[5])
    # HR readout "78" on right
    c.px(11, 6, gr[5])
    c.px(12, 6, fo[6])
    c.px(11, 7, gr[4])
    c.px(12, 7, gr[5])
    # Cyan SpO2 plethysmograph wave (y=11..13)
    c.px(3, 13, tl[3])
    c.px(4, 12, tl[4])
    c.px(5, 11, gl[6])
    c.px(6, 12, tl[5])
    c.px(7, 13, tl[3])
    c.px(8, 12, gl[5])
    c.px(9, 13, tl[4])
    # SpO2 numeric "99"
    c.px(11, 11, gl[6])
    c.px(12, 11, gl[5])
    c.px(11, 12, tl[4])
    c.px(12, 12, gl[6])

    # --- Right Vitals Monitor (ABP + Resp/CO2, x=17..29, y=2..16) ---
    c.hline(18, 28, 2, steel[1])
    c.hline(18, 28, 3, cw[3])
    c.hline(19, 24, 3, cw[4])
    c.hline(25, 27, 3, or_[4])  # amber telemetry beacon
    c.px(17, 3, steel[1])
    c.px(29, 3, steel[1])
    c.span(17, 4, 29, 16, cw[3])
    c.hline(18, 28, 4, wh[6])
    c.vline(17, 4, 15, steel[1])
    c.vline(29, 4, 15, steel[0])
    c.vline(28, 5, 15, cw[2])
    c.hline(17, 29, 16, steel[0])
    c.hline(18, 28, 15, cw[2])
    c.px(19, 15, gr[4])
    c.px(21, 15, steel[4])
    c.px(23, 15, rd[4])
    c.px(27, 15, wh[6])  # rotary dial

    # Right dark LCD screen (x=18..27, y=5..14)
    c.span(18, 5, 27, 14, ink[0])
    c.hline(18, 27, 5, kuro[1])
    # Red Arterial BP waveform (y=6..8)
    c.px(18, 8, rd[3])
    c.px(19, 6, rd[5])
    c.px(20, 7, rd[4])
    c.px(21, 8, rd[3])
    c.px(22, 6, rd[5])
    c.px(23, 7, rd[4])
    c.px(25, 6, rd[4])
    c.px(26, 6, rd[5])
    c.px(26, 7, rd[3])
    # Blue/Cyan CO2 capnogram box-wave (y=9..11)
    c.px(18, 11, bl[3])
    c.px(19, 10, bl[5])
    c.px(20, 10, gl[6])
    c.px(21, 11, bl[3])
    c.px(22, 10, bl[5])
    c.px(23, 10, gl[5])
    c.px(25, 10, gl[6])
    c.px(26, 10, bl[4])
    # Amber Resp / Temp footer boxes (y=12..13)
    c.hline(18, 21, 13, or_[4])
    c.px(22, 13, or_[5])
    c.hline(25, 26, 13, or_[5])

    # --- Medical Gas Headwall Utility Rail (x=1..30, y=19..26) ---
    # 3px 3/4 horizontal top shelf of headwall trunking
    c.hline(2, 29, 19, steel[1])
    c.hline(1, 30, 20, cw[4])
    c.hline(2, 24, 20, cw[5])
    c.hline(1, 30, 21, wh[6])
    c.px(1, 20, steel[1])
    c.px(30, 20, steel[1])
    c.px(1, 21, steel[2])
    c.px(30, 21, steel[1])

    # Front brushed medical trunking channel (y=22..26)
    c.span(1, 22, 30, 26, cw[3])
    c.hline(2, 29, 22, steel[3])  # upper eave crease
    c.hline(2, 29, 25, cw[2])
    c.hline(1, 30, 26, steel[0])
    c.vline(1, 22, 25, steel[1])
    c.vline(30, 22, 25, steel[0])
    c.hline(2, 29, 27, kuro[0])  # wall shadow below trunking

    # Color-coded DISS Medical Gas Outlets & Hospital Power along rail (y=23..25)
    # 1) O2 Green outlet (x=3..5)
    c.span(3, 23, 5, 25, gr[3])
    c.px(3, 23, gr[5])
    c.px(4, 23, gr[4])
    c.px(4, 24, ink[0])
    # 2) Medical Air Blue/White outlet (x=8..10)
    c.span(8, 23, 10, 25, bl[4])
    c.px(8, 23, wh[6])
    c.px(9, 23, bl[5])
    c.px(9, 24, ink[0])
    # 3) Vacuum Yellow/Amber outlet (x=13..15)
    c.span(13, 23, 15, 25, or_[3])
    c.px(13, 23, or_[5])
    c.px(14, 23, or_[4])
    c.px(14, 24, ink[0])
    # 4) Red Emergency Power Duplex Socket (x=18..21)
    c.span(18, 23, 21, 25, rd[3])
    c.hline(18, 20, 23, rd[4])
    c.px(19, 24, ink[0])
    c.px(20, 24, ink[0])

    # Vertical O2 Flowmeter Glass Tube & Humidifier Jar on right (x=24..28, y=18..29)
    # Flowmeter gauge column rising above rail
    c.span(25, 18, 26, 22, gl[4])
    c.vline(25, 18, 22, gl[6])
    c.px(25, 17, steel[4])
    c.px(26, 17, steel[2])
    c.px(25, 20, wh[6])  # floating silver ball
    c.px(27, 22, gr[4])  # green O2 flow dial
    # Translucent humidifier bottle hanging below (x=24..28, y=24..29)
    c.hline(25, 27, 23, gr[4])  # green cap
    c.span(24, 24, 28, 28, gl[3])
    c.vline(24, 24, 28, gl[1])
    c.vline(25, 24, 28, gl[6])  # bright specular reflection
    c.hline(25, 27, 26, gl[5])  # water meniscus line
    c.vline(28, 24, 28, gl[1])
    c.hline(25, 27, 29, gl[1])
    c.px(29, 28, kuro[0])

    # Coiled ECG patient lead cables & BP cuff hose draped below left side (y=26..30)
    c.px(6, 26, steel[4])  # cable hook
    c.line(5, 27, 4, 29, steel[2])
    c.line(4, 29, 7, 30, steel[1])
    c.line(7, 30, 9, 28, steel[3])
    c.line(9, 28, 7, 27, bl[3])
    c.px(5, 28, bl[4])
    c.px(8, 30, kuro[0])
    # Thin clear oxygen cannula tube looping from humidifier
    c.px(23, 27, gl[5])
    c.px(22, 28, gl[5])
    c.px(21, 29, gl[4])
    c.px(20, 28, gl[4])

    return c


# ---------------------------------------------------------------------------
# 2. mc-in-r10b-hosp-icu-pod (32x48)
#    등받이를 세운 병상, 인공호흡기 탑, 천장 붐에 매단 생체 모니터.
# ---------------------------------------------------------------------------
def draw_hosp_icu_pod() -> Canvas:
    c = Canvas(32, 48)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    gr = P["green"]
    fo = P["foliage"]
    tl = P["teal"]
    bl = P["blue"]
    or_ = P["orange"]
    rd = P["red"]

    # --- 1) Ceiling Boom Arm & Suspended Vitals Monitor (top-left x=1..10, y=0..15) ---
    # Ceiling drop column (x=4..5, y=0..5)
    c.vline(3, 0, 4, steel[1])
    c.vline(4, 0, 4, steel[5])
    c.vline(5, 0, 4, steel[3])
    c.vline(6, 0, 4, steel[1])
    c.hline(3, 6, 4, kuro[2])  # swivel joint collar
    c.hline(3, 8, 5, steel[4])  # articulated horizontal boom arm
    c.hline(3, 8, 6, steel[2])

    # Suspended ICU Monitor on boom (x=1..9, y=6..14)
    c.hline(2, 8, 6, steel[1])
    c.hline(2, 8, 7, cw[5])  # 2px Class B top bezel
    c.px(7, 7, gr[5])  # alarm LED
    c.span(1, 8, 9, 13, cw[3])
    c.vline(1, 7, 13, steel[1])
    c.vline(9, 7, 13, steel[0])
    c.hline(1, 9, 14, steel[1])
    c.hline(3, 7, 15, steel[3])  # bottom positioning handle
    # Monitor dark screen with ECG + SpO2
    c.span(2, 8, 8, 12, ink[0])
    c.px(2, 10, gr[4])
    c.px(3, 10, gr[4])
    c.px(4, 8, fo[6])  # ECG peak
    c.px(4, 9, gr[5])
    c.px(5, 10, gr[4])
    c.px(7, 9, gr[5])
    c.px(2, 11, gl[5])
    c.px(3, 11, gl[6])
    c.px(4, 12, tl[4])
    c.px(7, 11, gl[6])

    # --- 2) IV Stand & Mechanical Ventilator Tower (right side x=24..30, y=5..42) ---
    # Tall stainless IV mast (x=28, y=5..19)
    c.vline(28, 5, 19, steel[5])
    c.vline(27, 6, 19, steel[2])
    c.hline(25, 30, 5, steel[4])  # top ram's-horn hooks
    c.px(25, 6, steel[3])
    c.px(30, 6, steel[3])
    # Hanging clear IV saline bag (x=24..26, y=7..12)
    c.span(24, 7, 26, 12, gl[4])
    c.vline(24, 7, 12, gl[2])
    c.vline(25, 7, 11, wh[6])
    c.px(25, 13, gl[5])  # drip chamber
    # Smaller blue infusion bag (x=29..30, y=7..11)
    c.span(29, 7, 30, 11, bl[4])
    c.px(29, 8, bl[5])
    # IV infusion pump clamped on pole (x=26..29, y=14..17)
    c.span(26, 14, 29, 17, cw[3])
    c.hline(26, 29, 14, cw[5])
    c.px(27, 15, ink[0])
    c.px(28, 15, tl[5])
    c.px(27, 16, or_[4])

    # Grounded contact shadow under Ventilator & ICU Bed
    c.span(23, 40, 30, 42, ink[0])
    c.span(6, 44, 23, 46, ink[0])

    # Mechanical Ventilator Tower (x=24..30, y=19..40)
    # 4px deep 3/4 top cap (y=19..22)
    c.hline(25, 29, 19, steel[1])
    c.span(24, 20, 30, 21, cw[4])
    c.hline(25, 28, 20, cw[5])
    c.hline(24, 30, 22, wh[6])
    c.vline(24, 20, 39, steel[1])
    c.vline(30, 20, 39, steel[0])
    # Ventilator body front (y=23..38)
    c.span(25, 23, 29, 38, cw[3])
    c.vline(29, 23, 38, cw[2])
    # Ventilator touchscreen + clear bellows cylinder (y=24..29)
    c.span(25, 24, 27, 28, ink[0])
    c.px(25, 25, tl[5])
    c.px(26, 25, gl[6])
    c.px(26, 27, or_[4])
    # Clear rising bellows tube on right
    c.span(28, 24, 29, 29, gl[3])
    c.vline(28, 24, 29, gl[6])
    c.px(28, 26, wh[5])
    c.px(28, 28, wh[5])
    # Lower turbine chassis & medical blue stripe
    c.hline(25, 29, 30, bl[4])
    c.hline(25, 29, 31, steel[3])
    c.hline(26, 28, 33, steel[2])  # vent grille
    c.hline(26, 28, 35, steel[2])
    c.hline(24, 30, 39, steel[1])
    # Ventilator casters
    c.span(24, 40, 25, 41, kuro[2])
    c.px(24, 40, steel[4])
    c.span(29, 40, 30, 41, kuro[1])

    # --- 3) Raised-Backrest Hospital ICU Bed (x=5..22, y=10..45) ---
    # Molded ICU Headboard (x=7..20, y=10..15) with 3px 3/4 top edge
    c.hline(8, 19, 10, steel[1])
    c.hline(7, 20, 11, cw[5])
    c.hline(8, 19, 12, wh[6])
    c.span(7, 13, 20, 15, cw[3])
    c.span(9, 13, 12, 14, bl[3])  # blue hospital bumper insert
    c.span(15, 13, 18, 14, bl[3])
    c.vline(7, 11, 15, steel[1])
    c.vline(20, 11, 15, steel[0])

    # Bed deck frame sides
    c.vline(7, 15, 38, steel[1])
    c.vline(20, 15, 38, steel[0])

    # Inclined Fowler's Backrest Mattress (x=8..19, y=14..23)
    c.span(8, 14, 19, 23, cw[4])
    c.vline(8, 14, 23, cw[2])
    c.vline(19, 14, 23, cw[1])
    c.hline(8, 19, 23, cw[1])  # hinge crease where backrest meets flat seat

    # Plump White ICU Pillow on inclined backrest (x=10..17, y=14..19)
    c.hline(10, 17, 14, cw[1])
    c.span(10, 15, 17, 18, wh[6])
    c.vline(10, 15, 18, wh[5])
    c.hline(11, 16, 17, wh[5])
    c.hline(12, 15, 16, cw[3])  # soft head-indent crease
    c.vline(17, 15, 18, cw[2])
    c.hline(10, 17, 19, cw[1])  # crisp pillow underside cushion shadow
    # Tiny ECG sensor lead dot on upper sheet
    c.px(12, 21, tl[4])
    c.px(15, 21, or_[4])

    # Horizontal 3/4 Lower Mattress & Hospital Blue Blanket (x=8..19, y=24..37)
    # Crisp folded white top sheet cuff (y=24..26)
    c.span(8, 24, 19, 26, wh[5])
    c.hline(9, 17, 24, wh[6])
    c.vline(19, 24, 26, cw[3])
    c.hline(8, 19, 27, bl[1])  # crisp sheet-to-blanket shadow line

    # Sky-blue hospital cellular blanket (10px deep 3/4 top plane, y=28..37)
    c.span(8, 28, 19, 37, bl[4])
    c.span(9, 28, 14, 34, bl[5])  # upper-left directional light
    # Subtle longitudinal blanket drape folds
    c.vline(12, 29, 36, bl[3])
    c.vline(16, 28, 36, bl[3])
    c.vline(18, 28, 37, bl[3])
    c.vline(19, 28, 37, bl[2])
    c.hline(8, 19, 36, bl[3])

    # Split Molded Side Guardrails (left x=5..6, right x=21..22, y=17..35)
    for rx, hi, sh in ((5, cw[5], cw[3]), (21, cw[4], cw[2])):
        c.vline(rx, 18, 25, steel[1])
        c.vline(rx + 1, 17, 25, hi)
        c.px(rx + 1, 21, bl[4])  # rail control button
        c.px(rx + 1, 22, ink[0])  # slot gap
        # Second lower rail segment (y=27..35)
        c.vline(rx, 27, 35, steel[1])
        c.vline(rx + 1, 27, 35, sh)
        c.hline(rx, rx + 1, 27, hi)
        c.px(rx + 1, 31, ink[0])  # slot gap

    # Dual Corrugated Ventilator Breathing Hoses arcing onto bed (x=16..24, y=20..27)
    c.line(24, 27, 20, 23, bl[4])
    c.line(24, 28, 19, 24, wh[6])
    c.px(18, 22, cw[5])  # Y-piece connector on bed sheet
    c.px(19, 22, bl[5])

    # Molded ICU Footboard with Hanging Medical Chart (x=7..20, y=37..42)
    c.hline(7, 20, 37, steel[1])
    c.hline(7, 20, 38, wh[6])  # 2px 3/4 top edge of footboard
    c.hline(8, 19, 39, cw[4])
    c.span(7, 39, 20, 42, cw[3])
    c.vline(7, 38, 42, steel[1])
    c.vline(20, 38, 42, steel[0])
    c.hline(7, 20, 42, steel[1])
    # Blue bumper accents on footboard front
    c.span(8, 40, 11, 41, bl[3])
    c.span(17, 40, 19, 41, bl[2])
    # Clip-on patient medical chart in center (x=12..15, y=38..42)
    c.hline(13, 14, 38, steel[5])  # metal clip
    c.span(12, 39, 15, 42, wh[6])
    c.hline(13, 14, 40, bl[4])
    c.px(13, 41, steel[3])

    # Steel Undercarriage & Locking Hospital Casters (y=43..45)
    c.hline(9, 18, 43, steel[2])
    # Left front caster (x=7..9, y=43..45)
    c.span(7, 43, 9, 44, cw[4])
    c.px(7, 45, kuro[2])
    c.px(8, 45, kuro[1])
    c.px(9, 44, rd[4])  # red central-lock brake pedal
    # Right front caster (x=18..20, y=43..45)
    c.span(18, 43, 20, 44, cw[3])
    c.px(19, 45, kuro[2])
    c.px(20, 45, kuro[1])
    c.px(18, 44, gr[4])  # green steer pedal

    return c


# ---------------------------------------------------------------------------
# 3. mc-in-r11-amuse-speaker-stack (16x32)
#    큰 콘과 혼 트위터가 달린 검은 스피커.
# ---------------------------------------------------------------------------
def draw_amuse_speaker_stack() -> Canvas:
    c = Canvas(16, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    or_ = P["orange"]
    gr = P["green"]

    # Grounded contact shadow
    c.hline(2, 14, 30, ink[0])
    c.hline(3, 13, 31, kuro[0])

    # --- Upper Mid/High Horn Tweeter Cabinet (x=3..12, y=2..14) ---
    # 5px deep 3/4 top plane (y=2..6)
    c.hline(4, 11, 2, kuro[1])
    c.span(3, 3, 12, 5, kuro[3])
    c.hline(4, 9, 3, kuro[4])  # upper-left light on Tolex top
    c.px(5, 4, kuro[4])
    c.px(9, 4, kuro[2])
    # Recessed top pole-mount cup
    c.px(7, 4, kuro[1])
    c.px(8, 4, kuro[2])
    # Steel corner protectors on top unit
    c.px(3, 2, steel[3])
    c.px(3, 3, steel[5])
    c.px(12, 2, steel[2])
    c.px(12, 3, steel[4])
    c.px(3, 6, steel[5])
    c.px(12, 6, steel[4])
    # Crisp front-top arris highlight (y=6) + 1px shadow lip (y=7)
    c.hline(4, 11, 6, kuro[5])
    c.hline(3, 12, 7, ink[0])

    # Upper cabinet front baffle (y=8..14)
    c.span(3, 8, 12, 14, kuro[1])
    c.vline(3, 4, 14, kuro[0])
    c.vline(12, 4, 14, ink[0])
    # Flared rectangular compression horn tweeter (x=4..11, y=8..13)
    c.hline(4, 11, 8, kuro[3])
    c.hline(4, 11, 13, kuro[2])
    c.vline(4, 8, 13, kuro[4])  # left horn waveguide flare
    c.vline(11, 8, 13, kuro[2])
    c.span(5, 9, 10, 12, kuro[0])
    c.span(6, 10, 9, 11, ink[0])  # deep horn throat
    c.px(7, 10, steel[6])  # metallic compression driver phase plug
    c.px(8, 10, steel[4])
    c.px(5, 9, kuro[3])
    c.px(10, 12, kuro[2])
    # Active green crossover LED
    c.px(11, 14, gr[5])

    # --- Stepped Coupling Shoulder onto Wider 15" Subwoofer (x=2..13, y=15..29) ---
    # 1px slim intermediate stack rim (Class B intermediate stacked tier rule)
    c.hline(2, 13, 15, kuro[4])
    c.px(2, 15, steel[5])  # heavy steel bumper corners
    c.px(13, 15, steel[4])
    c.px(2, 16, steel[4])
    c.px(13, 16, steel[3])
    c.hline(3, 12, 16, ink[0])

    # Lower subwoofer cabinet body (x=2..13, y=17..29)
    c.span(2, 17, 13, 29, kuro[2])
    c.vline(2, 17, 28, kuro[0])
    c.vline(3, 17, 27, kuro[3])  # left baffle bevel catchlight
    c.vline(13, 17, 28, ink[0])
    # Recessed side bar-handles (breaks boxy vertical edges!)
    c.vline(2, 21, 23, ink[0])
    c.vline(3, 21, 23, kuro[1])
    c.vline(13, 21, 23, ink[0])

    # Large 15-inch Circular Woofer Cone (x=4..11, y=17..25)
    # Crisp dark outer surround recess + upper-left metal frame rim
    c.hline(6, 9, 17, ink[0])
    c.hline(6, 9, 25, ink[0])
    c.vline(4, 19, 23, ink[0])
    c.vline(11, 19, 23, ink[0])
    c.px(5, 18, ink[0])
    c.px(10, 18, ink[0])
    c.px(5, 24, ink[0])
    c.px(10, 24, ink[0])
    # Ribbed paper cone interior (lit upper-left, shaded lower-right)
    c.span(5, 19, 10, 23, kuro[2])
    c.hline(6, 9, 18, kuro[4])
    c.hline(6, 9, 24, kuro[1])
    c.px(5, 19, kuro[4])
    c.px(6, 19, kuro[4])
    c.px(5, 20, kuro[3])
    c.px(10, 22, kuro[1])
    c.px(10, 23, kuro[0])
    c.px(9, 23, kuro[1])
    # Convex glossy center dust cap (x=6..9, y=20..22)
    c.span(7, 20, 8, 22, kuro[3])
    c.vline(6, 20, 22, kuro[2])
    c.vline(9, 20, 22, kuro[1])
    c.px(7, 20, steel[6])  # crisp specular highlight on dust cap!
    c.px(8, 20, kuro[5])
    c.px(7, 21, kuro[4])
    c.px(8, 22, kuro[1])

    # Bottom dual bass-reflex ports & orange/silver badge (y=27..28)
    c.hline(4, 5, 27, ink[0])
    c.hline(10, 11, 27, ink[0])
    c.px(7, 27, or_[4])  # iconic orange PA badge!
    c.px(8, 27, steel[5])
    # Bottom steel corners & rubber feet
    c.px(2, 28, steel[4])
    c.px(13, 28, steel[3])
    c.hline(2, 13, 29, kuro[0])
    c.span(3, 29, 4, 30, kuro[1])
    c.span(11, 29, 12, 30, kuro[1])

    return c


# ---------------------------------------------------------------------------
# 4. mc-in-r11-art-plinth (16x32)
#    조명 유리 케이스 속 작은 조각.
# ---------------------------------------------------------------------------
def draw_art_plinth() -> Canvas:
    c = Canvas(16, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    rd = P["red"]
    or_ = P["orange"]
    cha = P["cha"]

    # Grounded gallery floor shadow
    c.hline(3, 13, 30, ink[0])
    c.px(14, 29, ink[0])

    # --- Upper Glass Vitrine Cube (x=3..12, y=3..16) ---
    # 5px deep 3/4 glass top plane (y=3..7)
    c.hline(4, 11, 3, gl[3])
    c.px(3, 3, gl[2])
    c.px(12, 3, gl[2])
    c.span(3, 4, 12, 6, gl[3])
    # Diagonal top glass reflection ribbon
    c.hline(4, 7, 4, gl[5])
    c.hline(6, 9, 5, gl[5])
    c.px(5, 4, wh[6])
    c.px(7, 5, gl[6])
    c.hline(4, 11, 6, gl[4])
    # Crisp front-top glass bevel edge (y=7)
    c.hline(3, 12, 7, gl[6])
    c.hline(4, 7, 7, wh[6])

    # Vitrine dark-tinted transparent look interior (x=4..11, y=8..14)
    c.span(4, 8, 11, 14, gl[1])
    # Back inner vertical glass corner edge hints (3/4 transparency depth!)
    c.vline(4, 8, 13, gl[2])
    c.vline(11, 8, 13, gl[0])
    # Front vertical glass edges
    c.vline(3, 4, 16, gl[5])
    c.vline(3, 7, 11, gl[6])
    c.vline(12, 4, 16, gl[3])
    # Subtle glass front glint streak
    c.px(4, 10, gl[4])
    c.px(5, 9, gl[4])
    c.px(11, 12, gl[3])

    # Crimson velvet display cushion inside vitrine (x=4..11, y=14..16, 3px 3/4 pad)
    c.hline(5, 10, 14, rd[3])
    c.hline(4, 11, 15, rd[2])
    c.hline(4, 11, 16, rd[1])
    c.px(6, 14, rd[4])  # spotlight pool on velvet

    # --- Illuminated Golden-Bronze Modernist Sculpture Inside (x=6..9, y=8..14) ---
    # Dark granite mini socle block (x=6..9, y=14..15)
    c.hline(6, 9, 14, kuro[3])
    c.hline(6, 9, 15, kuro[1])
    # Sculpted golden abstract figure / Möbius torso (y=8..13)
    c.px(7, 8, wh[6])   # top spotlight specular star!
    c.px(8, 8, cha[7])
    c.px(6, 9, cha[7])
    c.px(7, 9, or_[5])
    c.px(9, 9, cha[5])
    c.px(6, 10, or_[4])
    c.px(8, 10, or_[5])  # open negative-space hole at (7,10) = gl[1]!
    c.px(9, 10, cha[4])
    c.px(6, 11, cha[6])
    c.px(7, 11, or_[4])
    c.px(8, 11, cha[4])
    c.px(7, 12, or_[5])
    c.px(8, 12, cha[3])
    c.px(7, 13, cha[5])
    c.px(8, 13, cha[2])

    # --- Overhanging Brushed Platinum Museum Collar (x=2..13, y=17..18) ---
    c.hline(2, 13, 17, steel[5])
    c.hline(3, 8, 17, wh[6])
    c.px(2, 17, steel[2])
    c.px(13, 17, steel[1])
    c.hline(2, 13, 18, steel[2])
    c.px(2, 18, steel[1])
    c.px(13, 18, steel[0])

    # --- White Gallery Plinth Column (x=3..12, y=19..28) ---
    c.hline(3, 12, 19, cw[2])  # eave shadow under collar overhang
    c.span(3, 20, 12, 27, wh[5])
    c.span(4, 20, 7, 27, wh[6])  # bright upper-left lit face
    c.vline(10, 20, 27, cw[4])
    c.vline(11, 20, 27, cw[3])  # shaded right side
    c.vline(3, 19, 27, cw[1])
    c.vline(12, 19, 27, cw[0])

    # Dark Museum Curator Plaque on front (x=5..10, y=21..23)
    c.span(5, 21, 10, 23, kuro[1])
    c.px(6, 22, wh[6])
    c.px(7, 22, wh[4])
    c.px(9, 22, or_[4])

    # Recessed Dark Architectural Toe-Kick Base (x=4..11, y=28..29)
    c.hline(3, 12, 28, cw[1])
    c.span(4, 28, 11, 29, kuro[2])
    c.hline(4, 11, 29, kuro[1])

    return c


# ---------------------------------------------------------------------------
# 5. mc-in-r11-food-ticket-machine (16x32)
#    사진 버튼 줄과 동전 투입구, 식권 나오는 곳.
# ---------------------------------------------------------------------------
def draw_food_ticket_machine() -> Canvas:
    c = Canvas(16, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    kin = P["kinari"]
    cr = P["cream"]
    wh = P["white"]
    mp = P["maple"]
    rd = P["red"]
    or_ = P["orange"]
    gr = P["green"]
    bl = P["blue"]
    cha = P["cha"]

    # Grounded shadow
    c.hline(2, 14, 30, ink[0])

    # --- 5px Deep 3/4 Top Roof Plane (x=2..13, y=2..6) ---
    c.hline(3, 12, 2, kin[1])
    c.span(2, 3, 13, 5, kin[4])
    c.hline(3, 10, 3, kin[5])
    # Top ventilation slots
    c.hline(5, 7, 4, kin[2])
    c.hline(9, 10, 4, kin[2])
    c.vline(2, 3, 19, kin[0])
    c.vline(13, 3, 19, steel[0])
    # Crisp front-top edge highlight (y=6)
    c.hline(2, 13, 6, wh[6])
    c.px(2, 6, kin[1])
    c.px(13, 6, kin[1])

    # --- Glowing Red Ramen Shop Header Banner (x=3..12, y=7..9) ---
    c.span(3, 7, 12, 9, mp[4])
    c.hline(3, 12, 7, mp[2])  # 1px eave shadow under roof lip
    c.hline(4, 11, 8, rd[4])
    # Tiny white ramen bowl icon + warm kanji strokes
    c.px(4, 8, wh[6])
    c.px(5, 8, or_[5])
    c.px(5, 9, wh[5])
    c.px(7, 8, wh[6])
    c.px(9, 8, wh[6])
    c.px(11, 8, or_[5])

    # --- Recessed Photo-Menu Button Matrix (x=3..12, y=10..19) ---
    c.span(3, 10, 12, 19, kuro[1])
    # Row 1 (y=11..12): Three 2x2 large colorful Ramen Photo Buttons!
    # Button 1: Tonkotsu Ramen
    c.span(4, 11, 5, 12, or_[4])
    c.px(4, 11, wh[6])
    c.px(5, 11, or_[5])
    # Button 2: Spicy Miso Ramen
    c.span(7, 11, 8, 12, rd[4])
    c.px(7, 11, or_[5])
    c.px(8, 12, mp[3])
    # Button 3: Chashu / Rice Bowl
    c.span(10, 11, 11, 12, cha[6])
    c.px(10, 11, wh[6])
    c.px(11, 11, gr[4])

    # Rows 2, 3, 4 (y=14, 16, 18): Crisp individual ticket buttons
    row_colors = [
        (wh[6], or_[4], wh[5], gr[4]),
        (wh[5], rd[4], wh[6], bl[4]),
        (or_[5], wh[5], gr[4], bl[5]),
    ]
    for ry, cols in zip((14, 16, 18), row_colors):
        for bx, col in zip((4, 6, 8, 10), cols):
            c.px(bx, ry, col)
            c.px(bx + 1, ry, kin[3])

    # --- Protruding Stainless Customer Payment & Ticket Ledge (x=1..14, y=20..22) ---
    # Juts out 1px wider on left/right for distinct non-boxy kenbaiki silhouette
    c.hline(1, 14, 20, steel[6])
    c.px(1, 20, steel[2])
    c.px(14, 20, steel[1])
    c.span(1, 21, 14, 22, steel[3])
    c.vline(1, 21, 22, steel[1])
    c.vline(14, 21, 22, steel[0])
    # Green glowing bill acceptor (x=3..5, y=21)
    c.hline(3, 5, 21, gr[5])
    c.px(4, 21, ink[0])
    # Silver coin slot (x=7..8, y=21)
    c.px(7, 21, wh[6])
    c.px(8, 21, ink[0])
    # Ticket chute (x=10..12, y=21) + white paper meal ticket sticking out!
    c.hline(10, 12, 21, ink[0])
    c.px(11, 22, wh[6])  # dispensed white ramen ticket!
    c.px(11, 23, wh[5])

    # --- Lower Cream Enamel Service Door (x=2..13, y=23..29) ---
    c.span(2, 23, 13, 28, cr[4])
    c.hline(3, 12, 23, kin[2])  # shadow under jutting ledge
    c.px(11, 23, wh[5])  # keep ticket tip crisp!
    c.span(3, 24, 8, 28, cr[5])
    c.vline(12, 24, 28, cr[2])
    c.vline(2, 23, 28, kin[0])
    c.vline(13, 23, 28, steel[0])
    # Coin return cup (x=4..6, y=25..26) & lock cylinder (x=10, y=25)
    c.span(4, 25, 6, 26, kuro[1])
    c.hline(4, 6, 26, steel[4])
    c.px(10, 25, steel[5])
    # Base & leveling feet
    c.hline(2, 13, 29, kuro[1])
    c.px(3, 30, kuro[2])
    c.px(4, 30, kuro[1])
    c.px(11, 30, kuro[2])
    c.px(12, 30, kuro[1])

    return c


# ---------------------------------------------------------------------------
# 6. mc-in-r11-pub-atm (16x32)
#    카드 투입구·키패드·화면·지폐 구멍이 있는 파랑·흰 기기.
# ---------------------------------------------------------------------------
def draw_pub_atm() -> Canvas:
    c = Canvas(16, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    rd = P["red"]
    or_ = P["orange"]

    # Grounded shadow
    c.hline(3, 13, 30, ink[0])

    # --- Curved Sapphire-Blue Bank Crown (5px deep 3/4 arched hood, y=2..6) ---
    c.hline(4, 11, 2, nv[1])
    c.hline(3, 12, 3, bl[4])
    c.hline(4, 9, 3, bl[5])
    c.span(2, 4, 13, 5, bl[3])
    c.hline(3, 9, 4, bl[5])
    c.px(2, 4, nv[1])
    c.px(13, 4, nv[0])
    # Front illuminated blue ATM marquee rim (y=6..7)
    c.hline(2, 13, 6, bl[5])
    c.hline(4, 7, 6, wh[6])
    c.span(2, 7, 13, 8, bl[2])
    # Glowing white/cyan ATM emblem pixels on marquee
    c.px(5, 7, wh[6])
    c.px(7, 7, gl[6])
    c.px(9, 7, wh[6])
    c.px(10, 7, gl[5])

    # --- Curved Blue Side Privacy Wings (x=1..2 and x=13..14, y=8..19) ---
    # Distinct winged kiosk silhouette (wider upper hood/wings, narrower vault base)
    c.vline(1, 9, 18, nv[1])
    c.vline(2, 8, 19, bl[4])
    c.vline(13, 8, 19, bl[2])
    c.vline(14, 9, 18, nv[0])

    # --- Recessed Terminal Alcove: Touchscreen + Card Reader (x=3..12, y=9..16) ---
    c.span(3, 9, 12, 16, cw[3])
    c.hline(3, 12, 9, cw[1])  # deep hood shadow
    # Backlit Cyan/Blue Bank LCD Screen (x=3..8, y=10..15)
    c.span(3, 10, 8, 15, nv[1])
    c.span(4, 11, 7, 14, gl[5])
    c.px(4, 11, wh[6])
    c.px(5, 11, gl[6])
    c.hline(4, 6, 13, bl[3])  # on-screen button bars
    c.px(7, 13, or_[4])
    # Right Instrument Bezel: Glowing Green Card Slot + Receipt Slot (x=10..11)
    c.span(10, 10, 11, 12, gr[4])
    c.px(10, 10, gr[5])
    c.px(10, 11, ink[0])  # card insertion slot
    c.px(11, 11, ink[0])
    c.hline(10, 11, 14, steel[4])  # receipt printer slot
    c.hline(10, 11, 15, ink[0])

    # --- Forward-Sloped 3/4 PIN Keypad & Cash Dispenser Desk (x=2..13, y=17..21) ---
    # 3px horizontal/angled white keypad deck (y=17..19)
    c.hline(3, 12, 16, cw[1])  # crisp recess line behind jutting keypad shelf
    c.hline(2, 13, 17, wh[5])
    c.span(2, 18, 13, 19, wh[6])
    c.px(2, 18, bl[3])
    c.px(13, 18, bl[2])
    c.px(2, 19, bl[4])
    c.px(13, 19, bl[2])
    # Recessed metallic PIN pad matrix (x=5..9, y=17..18)
    c.span(5, 17, 9, 18, steel[3])
    c.px(5, 17, steel[5])
    c.px(7, 17, steel[5])
    c.px(6, 18, steel[5])
    c.px(8, 18, steel[5])
    c.px(9, 17, rd[4])   # cancel key
    c.px(9, 18, gr[5])   # enter key
    # Front edge of shelf + Wide Banknote Cash Dispenser Shutter (y=20..21)
    c.hline(2, 13, 20, cw[3])
    c.hline(2, 13, 21, cw[2])
    c.px(2, 20, nv[1])
    c.px(13, 20, nv[0])
    c.hline(4, 10, 21, ink[0])  # cash dispenser slot!
    c.hline(5, 9, 20, steel[4])
    c.px(11, 20, gr[5])

    # --- Narrower White & Blue Vault Base (x=3..12, y=22..29) ---
    c.span(3, 22, 12, 28, wh[5])
    c.hline(4, 11, 22, cw[2])  # shadow under keypad shelf overhang
    # Crisp vertical bank blue brand stripe on left
    c.span(4, 23, 5, 28, bl[4])
    c.vline(4, 23, 28, bl[5])
    # Vault panel seam & security lock on white body
    c.vline(11, 23, 28, cw[3])
    c.vline(3, 22, 28, steel[1])
    c.vline(12, 22, 28, steel[0])
    c.hline(6, 10, 25, cw[3])
    c.px(9, 26, steel[4])
    # Dark steel plinth kickplate
    c.hline(3, 12, 29, kuro[1])
    c.px(4, 29, kuro[2])

    return c


# ---------------------------------------------------------------------------
# 7. mc-in-r11-pub-ticket-dispenser (16x32)
#    찢는 번호표, 큰 버튼, 빨간 호출 표시.
# ---------------------------------------------------------------------------
def draw_pub_ticket_dispenser() -> Canvas:
    c = Canvas(16, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    or_ = P["orange"]
    bl = P["blue"]

    # --- 1) Weighted Elliptical Floor Disc Base (x=3..12, y=27..30) ---
    c.hline(4, 12, 30, ink[0])  # floor shadow
    c.hline(4, 11, 27, steel[4])
    c.hline(3, 12, 28, steel[5])
    c.hline(4, 8, 28, wh[6])
    c.px(3, 28, steel[2])
    c.px(12, 28, steel[1])
    c.hline(3, 12, 29, kuro[2])
    c.hline(4, 11, 29, kuro[1])

    # --- 2) Slender Cylindrical Chrome Stand Post (x=6..9, y=21..27) ---
    c.vline(6, 21, 27, steel[1])
    c.vline(7, 21, 27, wh[6])    # bright cylinder specular core
    c.vline(8, 21, 27, steel[4])
    c.vline(9, 21, 27, steel[1])

    # --- 3) Top Red Call-Number LED Box ("현재 호출", x=3..12, y=2..10) ---
    # 4px deep 3/4 dark top casing (y=2..5)
    c.hline(4, 11, 2, kuro[1])
    c.span(3, 3, 12, 4, kuro[3])
    c.hline(4, 9, 3, kuro[4])
    c.hline(3, 12, 5, kuro[5])
    c.px(3, 3, kuro[1])
    c.px(12, 3, kuro[0])
    # Dark LED matrix screen with bright red glowing call digits (y=6..10)
    c.span(3, 6, 12, 10, kuro[1])
    c.vline(3, 5, 10, kuro[0])
    c.vline(12, 5, 10, ink[0])
    c.span(4, 6, 11, 9, ink[0])
    # Red call arrow + 3-row 7-segment digital counter ("108")
    c.px(4, 7, or_[5])   # glowing call indicator dot
    c.vline(6, 6, 8, rd[5])   # digit "1"
    c.vline(8, 6, 8, rd[4])   # digit "0" left
    c.px(9, 6, or_[5])
    c.px(9, 8, rd[5])
    c.vline(10, 6, 8, rd[5])  # digit "0" right
    # Slim chrome neck (x=6..9, y=11..12)
    c.vline(6, 11, 12, steel[1])
    c.vline(7, 11, 12, steel[5])
    c.vline(8, 11, 12, steel[3])
    c.vline(9, 11, 12, steel[1])

    # --- 4) Rounded Podium Dispenser Pod (x=2..13, y=13..21) ---
    # 5px deep 3/4 angled podium top face (y=13..17)
    c.hline(4, 11, 13, steel[1])
    c.hline(3, 12, 14, cw[4])
    c.span(2, 15, 13, 16, wh[5])
    c.vline(2, 15, 20, steel[1])
    c.vline(13, 15, 20, steel[0])
    c.hline(3, 12, 17, wh[6])  # crisp front lip highlight
    # Blue guide badge on left + Recessed Collar & Raised Red Tactile Dome Button
    c.hline(4, 5, 15, bl[4])
    c.px(4, 16, cw[3])
    c.span(7, 14, 11, 16, steel[2])  # dark button bezel ring
    c.span(8, 14, 10, 15, rd[4])     # raised red push-button dome
    c.px(8, 14, wh[6])               # specular button glint
    c.px(9, 14, rd[5])

    # Front face of dispenser pod (y=18..21)
    c.span(3, 18, 12, 20, cw[3])
    c.vline(11, 18, 20, cw[2])
    c.vline(12, 18, 20, cw[1])
    c.hline(3, 12, 21, steel[1])
    # Serrated ticket cutter slot (x=5..10, y=19)
    c.hline(5, 10, 18, steel[4])
    c.hline(5, 10, 19, ink[0])

    # --- 5) Tear-Off White Paper Queue Ticket Hanging Out (x=6..8, y=20..23) ---
    c.span(6, 20, 8, 22, wh[6])
    c.vline(8, 20, 22, cw[4])
    c.px(6, 23, wh[6])  # diagonal torn paper corner!
    c.px(7, 23, wh[5])
    c.px(7, 21, rd[4])  # tiny printed red queue number on paper!

    return c


# ---------------------------------------------------------------------------
# 8. mc-in-r11-amuse-bowling-pins (16x48)
#    삼각형으로 선 열 개 핀, 검은 핀세터 후드.
# ---------------------------------------------------------------------------
def draw_amuse_bowling_pins() -> Canvas:
    c = Canvas(16, 48)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    tl = P["teal"]
    or_ = P["orange"]
    fw = P["floorwood"]
    cd = P["cedar"]
    dw = P["darkwood"]

    # --- 1) Upper Black Pinsetter Machine Hood (x=0..15, y=1..15) ---
    # 6px deep 3/4 top deck of pinsetter hood (y=1..6)
    c.hline(1, 14, 1, kuro[1])
    c.span(0, 2, 15, 5, kuro[3])
    c.hline(1, 11, 2, kuro[4])  # upper-left sheen
    c.hline(2, 8, 3, kuro[4])
    # Mechanical hatch seams & bolts on hood roof
    c.vline(4, 2, 5, kuro[2])
    c.vline(11, 2, 5, kuro[2])
    c.px(2, 4, steel[4])
    c.px(13, 4, steel[3])
    c.vline(0, 2, 14, kuro[0])
    c.vline(15, 2, 14, ink[0])
    # Crisp front roof edge (y=6)
    c.hline(0, 15, 6, kuro[5])
    c.px(0, 6, kuro[2])
    c.px(15, 6, kuro[1])

    # Front Pinsetter Masking Fascia (y=7..13)
    c.span(1, 7, 14, 12, kuro[1])
    c.hline(1, 14, 7, ink[0])  # roof eave shadow
    # Retro bowling-alley glowing cyan neon trim strip (y=8)
    c.hline(2, 13, 8, tl[4])
    c.hline(3, 9, 8, tl[5])
    # Illuminated lane number badge in center (x=6..9, y=9..11)
    c.span(6, 9, 9, 11, ink[0])
    c.px(7, 9, or_[5])
    c.px(8, 9, wh[6])
    c.px(8, 10, or_[5])
    c.px(7, 11, or_[4])
    c.px(8, 11, or_[5])
    # Metallic horizontal automatic pin sweep bar (x=1..14, y=13..14)
    c.hline(1, 14, 13, steel[5])
    c.hline(3, 10, 13, steel[6])
    c.hline(1, 14, 14, steel[2])

    # Deep dark pinsetter pit opening behind back row (y=15..18)
    c.span(1, 15, 14, 18, ink[0])

    # --- 2) Side Gutters & Lacquered Maple Pin Deck (y=15..47) ---
    # Concave dark side gutters at x=0 and x=15
    c.vline(0, 15, 45, kuro[0])
    c.vline(0, 22, 45, kuro[1])
    c.vline(15, 15, 45, ink[0])
    c.vline(15, 24, 45, kuro[0])

    # Lacquered maple wood pin deck (x=1..14, y=18..45)
    for y in range(18, 46):
        for x in range(1, 15):
            # Subtle vertical narrow maple lane strips (low-contrast wood sheen)
            if y < 20:
                base = fw[2] if (x % 3 != 0) else fw[1]
            elif y < 24:
                base = fw[3] if (x % 2 == 0) else cd[3]
            else:
                base = cd[5] if (x in (3, 4, 7, 8, 11)) else fw[4]
                if x >= 12:
                    base = fw[3]
            c.px(x, y, base)

    # Lane targeting rangefinder arrows & pin spots at front of deck (y=42..44)
    c.px(4, 43, fw[2])
    c.px(7, 42, fw[2])
    c.px(8, 42, fw[2])
    c.px(7, 43, fw[1])
    c.px(11, 43, fw[2])

    # 3/4 Front Edge & Thickness of Wood Lane Deck (y=45..47)
    c.hline(1, 14, 45, cd[6])
    c.hline(0, 15, 46, fw[2])
    c.hline(1, 14, 46, fw[3])
    c.hline(0, 15, 47, dw[0])

    # --- 3) 10 White Bowling Pins in a 4-3-2-1 Triangle Pointing South ---
    # Crisp 7px bottle pins with ONE iconic red neck ring & dark contour separation!
    def draw_pin(x0: int, y0: int, hero: bool = False) -> None:
        # Grounded contact shadow on maple deck
        c.px(x0, y0 + 7, fw[1])
        c.px(x0 + 1, y0 + 7, dw[1])
        if x0 + 2 <= 14:
            c.px(x0 + 2, y0 + 6, fw[1])
            c.px(x0 + 2, y0 + 5, fw[2])
        # Crisp dark halo above crown so front-row heads never merge into back-row bellies
        if y0 >= 19:
            c.px(x0, y0 - 1, fw[1])
            c.px(x0 + 1, y0 - 1, dw[2])
        # Rounded white crown & head (dy=0..1)
        c.px(x0, y0, wh[6])
        c.px(x0 + 1, y0, cw[4])
        c.px(x0, y0 + 1, wh[6])
        c.px(x0 + 1, y0 + 1, wh[4])
        # Narrowed neck with single bright red bowling-pin collar (dy=2)
        c.px(x0, y0 + 2, rd[5] if hero else rd[4])
        c.px(x0 + 1, y0 + 2, rd[2])
        # Plump curved white bottle belly (dy=3..6)
        c.px(x0, y0 + 3, wh[6])
        c.px(x0 + 1, y0 + 3, wh[5])
        c.px(x0, y0 + 4, wh[6])
        c.px(x0 + 1, y0 + 4, cw[4])
        c.px(x0, y0 + 5, wh[6])
        c.px(x0 + 1, y0 + 5, cw[3])
        c.px(x0, y0 + 6, wh[4])
        c.px(x0 + 1, y0 + 6, cw[1])
        if hero:
            # Fuller bottle belly on front #1 headpin
            c.px(x0 - 1, y0 + 4, wh[5])
            c.px(x0 - 1, y0 + 5, cw[4])
            c.px(x0 + 2, y0 + 4, cw[3])
            c.px(x0 + 2, y0 + 5, cw[1])

    # Row 4 (Back row, 4 pins: #7, #8, #9, #10)
    for px0 in (1, 5, 9, 13):
        draw_pin(px0, 14)
    # Row 3 (3 pins: #4, #5, #6)
    for px0 in (3, 7, 11):
        draw_pin(px0, 20)
    # Row 2 (2 pins: #2, #3)
    for px0 in (5, 9):
        draw_pin(px0, 26)
    # Row 1 (Front #1 Headpin)
    draw_pin(7, 33, hero=True)

    return c


# ---------------------------------------------------------------------------
# 9. mc-in-r11-amuse-mixing-desk (32x32)
#    페이더 줄과 노브 띠, 빛나는 미터 브리지.
# ---------------------------------------------------------------------------
def draw_amuse_mixing_desk() -> Canvas:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    wh = P["white"]
    gl = P["glass"]
    gr = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    or_ = P["orange"]
    rd = P["red"]
    cha = P["cha"]
    dw = P["darkwood"]

    # --- 1) Open Studio Stand Legs & Audio Snake Underneath (y=23..30) ---
    # Grounded shadows under left/right studio stand feet & cable bundle
    c.hline(3, 9, 30, ink[0])
    c.hline(22, 28, 30, ink[0])
    c.hline(14, 18, 30, ink[0])

    # Horizontal recessed crossbeam & multi-core snake loom
    c.hline(7, 24, 25, kuro[1])
    c.hline(7, 24, 26, kuro[0])
    # Bundled studio snake cable dropping from center
    c.vline(15, 24, 29, kuro[2])
    c.vline(16, 24, 29, kuro[0])
    c.px(15, 27, bl[3])  # cable velcro wrap

    # Left & Right heavy steel Z-stand pedestals (x=4..7 and x=24..27, y=24..29)
    for lx in (4, 24):
        c.vline(lx, 24, 28, steel[1])
        c.vline(lx + 1, 24, 28, steel[5])
        c.vline(lx + 2, 24, 28, steel[3])
        c.vline(lx + 3, 24, 28, kuro[0])
        # Wide stabilizer foot (x=lx-1 .. lx+4, y=29)
        c.hline(lx - 1, lx + 4, 29, steel[3])
        c.hline(lx, lx + 2, 29, steel[5])
        c.px(lx - 1, 29, kuro[1])
        c.px(lx + 4, 29, kuro[0])

    # --- 2) RaisedGlowing Meter Bridge along Back (x=3..28, y=4..9) ---
    # 3px 3/4 top hood of meter bridge (y=4..6)
    c.hline(4, 27, 4, kuro[1])
    c.hline(3, 28, 5, kuro[4])
    c.hline(4, 20, 5, kuro[5])
    c.hline(3, 28, 6, steel[5])  # crisp front bevel of meter bridge

    # Recessed dark meter window (x=4..27, y=7..9)
    c.span(4, 7, 27, 9, ink[0])
    # 8 Channel LED Bargraph Level Meters (x=5..19, pulsing live levels!)
    meter_heights = [2, 3, 1, 3, 2, 2, 3, 1]
    for idx, mh in enumerate(meter_heights):
        mx = 5 + idx * 2
        c.px(mx, 9, gr[4])
        if mh >= 2:
            c.px(mx, 8, gr[5] if mh == 2 else or_[4])
        if mh >= 3:
            c.px(mx, 7, rd[5] if idx == 3 else or_[5])
    # Twin Warm Backlit Analog Master VU Meters on right (x=22..26, y=7..9)
    c.span(22, 7, 23, 9, or_[5])
    c.px(22, 7, cha[7])
    c.px(23, 8, rd[3])  # VU needle!
    c.span(25, 7, 26, 9, or_[5])
    c.px(25, 7, cha[7])
    c.px(26, 8, rd[3])

    # --- 3) Deep 3/4 Top Control Surface: Knob Strips + Fader Bank (x=4..27, y=10..20) ---
    c.span(4, 10, 27, 20, kuro[2])
    c.hline(4, 27, 10, kuro[1])  # shadow crease below meter bridge
    c.vline(21, 10, 20, kuro[1])  # master section divider

    # Channel strips (8 columns at x=5,7,9,11,13,15,17,19)
    fader_y = [17, 16, 18, 15, 17, 17, 16, 19]
    for idx, fy in enumerate(fader_y):
        cx = 5 + idx * 2
        # Channel divider shadow
        if idx > 0:
            c.vline(cx - 1, 11, 20, kuro[1])
        # EQ & Aux Rotary Knob rows (y=11..14)
        c.px(cx, 11, rd[4] if idx in (1, 3) else or_[4])   # Gain / Preamp pot
        c.px(cx, 12, tl[5])                                 # High-Mid EQ pot
        c.px(cx, 13, bl[5])                                 # Aux Send pot
        c.px(cx, 14, gr[5] if idx != 7 else rd[5])          # On / Mute LED!
        # Vertical Motorized Fader Track (y=15..20)
        c.vline(cx, 15, 20, ink[0])
        # Crisp bright motorized Fader Cap along active mix curve!
        c.px(cx, fy, wh[6])
        if fy + 1 <= 20:
            c.px(cx, fy + 1, steel[4])

    # Master Control Section on right (x=22..27, y=11..20)
    # Mini cyan digital scene OLED screen (x=22..25, y=11..12)
    c.span(22, 11, 25, 12, gl[5])
    c.px(22, 11, wh[6])
    c.px(26, 11, gr[5])
    c.px(26, 12, or_[4])
    # Master rotary jog / monitor wheel (x=25..26, y=13..14)
    c.span(25, 13, 26, 14, steel[5])
    c.px(25, 13, wh[6])
    c.px(22, 14, bl[4])
    c.px(23, 14, tl[4])
    # Twin Red Stereo Master Faders (x=22 and x=24, y=15..20)
    for mfx in (22, 24):
        c.vline(mfx, 15, 20, ink[0])
        c.px(mfx, 16, rd[5])
        c.px(mfx, 17, rd[3])
    # Talkback / solo status buttons (x=26)
    c.px(26, 16, or_[5])
    c.px(26, 18, wh[5])

    # --- 4) Sculpted Walnut Wood Side Cheeks (x=1..3 and x=28..30, y=5..23) ---
    # Stepped profile: rises at back y=5..9 for meter bridge, slopes forward y=10..23
    for sx, outer, top_c, body_c, shade_c in (
        (1, dw[1], cha[6], cha[4], cha[2]),
        (28, cha[2], cha[5], cha[3], dw[0]),
    ):
        c.vline(sx, 6, 22, outer if sx == 1 else shade_c)
        c.span(sx + 1, 5, sx + 1, 9, top_c)
        c.span(sx + 1, 10, sx + 1, 22, body_c)
        c.vline(sx + 2, 5, 22, shade_c if sx == 28 else body_c)
        c.px(sx + 1, 5, cha[7] if sx == 1 else cha[5])
        c.px(sx + 1, 10, cha[6] if sx == 1 else cha[4])  # stepped cheek bevel glint
        c.hline(sx, sx + 2, 23, dw[0])

    # --- 5) Padded Black Leather Front Armrest Bolster (x=2..29, y=21..23) ---
    c.hline(2, 29, 21, kuro[4])
    c.hline(4, 21, 21, kuro[5])  # leather specular sheen
    c.hline(2, 29, 22, kuro[2])
    c.hline(2, 29, 23, ink[0])
    # Coiled studio headphone cord hanging under left front bolster (x=6..8, y=23..26)
    c.px(6, 22, steel[5])  # 1/4" headphone plug
    c.px(6, 24, kuro[2])
    c.px(7, 25, kuro[3])
    c.px(8, 24, kuro[1])

    return c


# ---------------------------------------------------------------------------
# 10. mc-in-r11-home-chabudai (32x32)
#     칠기 상판에 찻주전자·잔·센베 쟁반.
# ---------------------------------------------------------------------------
def draw_home_chabudai() -> Canvas:
    c = Canvas(32, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    steel = P["steel"]
    kin = P["kinari"]
    wh = P["white"]
    mp = P["maple"]
    aka = P["aka"]
    cha = P["cha"]
    dw = P["darkwood"]
    or_ = P["orange"]
    fo = P["foliage"]
    gr = P["green"]
    md = P["midori"]

    # --- 1) Grounded Elliptical Floor Shadow & Rear Folding Legs ---
    for y in range(25, 30):
        dy = (y - 27.0) / 2.4
        for x in range(5, 27):
            dx = (x - 15.5) / 11.2
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, ink[0])

    # Rear recessed legs peeking under table (x=9..10 and x=21..22, y=22..25)
    c.span(9, 22, 10, 25, dw[1])
    c.vline(10, 22, 25, dw[0])
    c.span(21, 22, 22, 25, dw[1])
    c.vline(22, 22, 25, dw[0])

    # --- 2) Smooth 3/4 Elliptical Urushi-Lacquer Tabletop & Rim Skirt ---
    # Center = (15.5, 13.5), rx = 13.6 (x=2..29), ry = 7.6 (y=6..21)
    cx, cy = 15.5, 13.5
    rx, ry = 13.6, 7.6

    # First draw 3px vertical 3/4 front skirt/apron (shifted +1..+3 in Y)
    for dy_off in (3, 2, 1):
        for y in range(12, 25):
            ny = (y - (cy + dy_off)) / ry
            for x in range(2, 30):
                nx = (x - cx) / rx
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if dy_off == 3:
                        col = dw[0]
                    elif dy_off == 2:
                        col = mp[0] if x > 18 else mp[1]
                    else:
                        col = mp[1] if x > 20 else mp[2]
                    c.px(x, y, col)

    # Now paint the smooth elliptical lacquer top surface
    for y in range(5, 23):
        ny = (y - cy) / ry
        for x in range(2, 30):
            nx = (x - cx) / rx
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                # Distance to rim for clean outer dark border & raised lip highlight
                if d2 >= 0.87:
                    # Outer 1px rim border (deep lacquer darkwood/maple, never #000000)
                    col = dw[1] if (nx + ny) < 0 else dw[0]
                elif d2 >= 0.72:
                    # Raised molded chabudai rim lip
                    if nx + ny < -0.35:
                        col = aka[5]  # bright upper-left lacquer rim gleam
                    elif nx + ny < 0.35:
                        col = aka[3]
                    else:
                        col = mp[3]
                else:
                    # Glossy crimson-mahogany Urushi lacquer interior field
                    sheen = nx * 0.65 + ny * 0.75
                    if sheen < -0.42:
                        col = aka[4]  # broad soft upper-left specular lacquer sheen
                    elif sheen < -0.10:
                        col = mp[3]
                    elif sheen < 0.38:
                        col = mp[2]
                    else:
                        col = mp[1]
                c.px(x, y, col)

    # --- 3) Two Curved Front Folding Chabudai Legs (y=21..28) ---
    # Left front curved cabriole leg (x=5..7, y=21..28)
    c.span(5, 21, 7, 27, mp[2])
    c.vline(5, 21, 27, dw[1])
    c.vline(6, 22, 27, aka[3])  # lit leg ridge
    c.vline(7, 22, 27, dw[1])
    c.px(6, 28, mp[2])
    c.px(7, 28, dw[0])
    # Right front curved cabriole leg (x=24..26, y=21..28)
    c.span(24, 21, 26, 27, mp[1])
    c.vline(24, 22, 27, mp[2])
    c.vline(25, 22, 27, mp[1])
    c.vline(26, 21, 27, dw[0])
    c.px(24, 28, mp[1])
    c.px(25, 28, dw[0])

    # --- 4) Tea Set & Woven Senbei Tray on the Lacquer Tabletop ---
    # A) Dark Cast-Iron Tetsubin / Kyusu Teapot on Trivet (x=8..14, y=8..14)
    c.hline(9, 13, 14, dw[0])  # trivet & contact shadow on lacquer
    c.span(9, 10, 13, 13, kuro[2])
    c.hline(10, 12, 9, kuro[3])
    c.vline(9, 10, 12, kuro[4])
    c.vline(13, 10, 13, kuro[0])
    c.px(10, 10, steel[6])  # specular cast-iron glint
    c.px(11, 9, cha[6])     # brass lid finial knob
    # Arched black iron teapot handle above lid (x=10..12, y=7..8)
    c.hline(10, 12, 7, kuro[4])
    c.px(9, 8, kuro[3])
    c.px(13, 8, kuro[1])
    # Pouring spout on right (x=14, y=10..11)
    c.px(14, 10, kuro[4])
    c.px(14, 11, kuro[2])

    # B) Two Ceramic Yunomi Teacups with Green Sencha Tea (y=15..17)
    for tx, ty in ((7, 15), (12, 15)):
        c.hline(tx, tx + 2, ty + 3, dw[0])  # cup contact shadow
        c.span(tx, ty, tx + 2, ty + 2, kin[4])
        c.vline(tx, ty, ty + 2, wh[6])
        c.vline(tx + 2, ty, ty + 2, kin[2])
        c.px(tx + 1, ty, fo[5])  # bright green tea surface inside cup!
        c.px(tx + 1, ty + 1, kin[5])

    # C) Oval Woven Bamboo Senbei (Rice Cracker) Tray (x=16..24, y=10..16)
    c.hline(18, 23, 16, dw[0])  # rounded tray contact shadow
    # Smooth elliptical bamboo tray rim & interior
    c.hline(18, 22, 10, cha[6])
    c.hline(17, 23, 11, cha[4])
    c.span(16, 12, 24, 14, cha[2])
    c.hline(17, 23, 15, cha[4])
    c.px(16, 12, cha[6])
    c.px(16, 13, cha[5])
    c.px(16, 14, cha[4])
    c.px(24, 12, cha[3])
    c.px(24, 13, cha[2])
    c.px(24, 14, dw[1])
    # Three distinct round golden-toasted Senbei crackers + dark Nori wrap!
    # Cracker 1 (back-left round cracker, x=17..19, y=11..13)
    c.hline(18, 19, 11, or_[5])
    c.hline(17, 19, 12, or_[4])
    c.px(18, 12, fo[0])  # nori seaweed square
    c.px(18, 13, or_[3])
    # Cracker 2 (back-right round cracker, x=21..23, y=11..13)
    c.hline(21, 22, 11, cha[7])
    c.hline(21, 23, 12, cha[6])
    c.px(22, 12, fo[0])  # nori wrap
    c.px(22, 13, cha[4])
    # Cracker 3 (front overlapping round cracker, x=19..21, y=13..14)
    c.hline(19, 21, 13, or_[5])
    c.px(20, 13, cha[7])
    c.hline(19, 21, 14, or_[4])
    c.px(20, 14, md[0])  # nori wrap

    return c


BUILDERS = {
    "mc-in-r10b-hosp-vitals-bank": (32, 32, draw_hosp_vitals_bank),
    "mc-in-r10b-hosp-icu-pod": (32, 48, draw_hosp_icu_pod),
    "mc-in-r11-amuse-speaker-stack": (16, 32, draw_amuse_speaker_stack),
    "mc-in-r11-art-plinth": (16, 32, draw_art_plinth),
    "mc-in-r11-food-ticket-machine": (16, 32, draw_food_ticket_machine),
    "mc-in-r11-pub-atm": (16, 32, draw_pub_atm),
    "mc-in-r11-pub-ticket-dispenser": (16, 32, draw_pub_ticket_dispenser),
    "mc-in-r11-amuse-bowling-pins": (16, 48, draw_amuse_bowling_pins),
    "mc-in-r11-amuse-mixing-desk": (32, 32, draw_amuse_mixing_desk),
    "mc-in-r11-home-chabudai": (32, 32, draw_home_chabudai),
}


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    spec_items = {it["id"]: it for it in spec["items"]}
    assert set(spec_items.keys()) == set(BUILDERS.keys()), "Builder/spec ID mismatch"

    for item_id, (ew, eh, fn) in BUILDERS.items():
        it = spec_items[item_id]
        assert (it["w"] * 16, it["h"] * 16) == (ew, eh), f"Size mismatch for {item_id}"
        canvas = fn()
        assert (canvas.w, canvas.h) == (ew, eh)
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({ew}x{eh})")


if __name__ == "__main__":
    main()
