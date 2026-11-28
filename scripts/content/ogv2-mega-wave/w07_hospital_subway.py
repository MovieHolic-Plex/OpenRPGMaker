#!/usr/bin/env python3
"""Agent 7 of 10 — object-gen-v2 Pure 1-Pass Generator:
6 High-Frequency Hospital, Pharmacy & Subway Station sprites for modern_city.

Outputs 1x PNGs strictly locked to harness/object-gen-v2/palettes/fable-city.json
with binary alpha {0, 255} and zero pure-black (#000000) pixels.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/art-beodeul-objects-tie-4a066dd020f46d0a")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/modern-city/ogv2-wave-all/pieces"

sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def _hex_to_rgba(h: str) -> RGBA:
    s = h.strip()
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)


def _load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {
        k: [_hex_to_rgba(c) for c in v] for k, v in raw.items()
    }
    # Extend coolwhite (6 stops 0..5) with white[6] (#fcfaf4) as stop 6 for crisp speculars
    ramps["cw"] = [*ramps["coolwhite"], ramps["white"][6]]
    return ramps


RAMPS = _load_ramps()
ALLOWED_RGB = load_palette(PALETTE_PATH)


def C(ramp: str, idx: int) -> RGBA:
    arr = RAMPS[ramp]
    i = max(0, min(len(arr) - 1, idx))
    return arr[i]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, color: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = color

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, color: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: RGBA) -> None:
        for y in range(y1, y2 + 1):
            self.hline(x1, x2, y, color)

    def rrect(self, x1: int, y1: int, x2: int, y2: int, color: RGBA, cut: int = 1) -> None:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                dx = min(x - x1, x2 - x)
                dy = min(y - y1, y2 - y)
                if dx + dy < cut:
                    continue
                self.set(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [c for row in self.px for c in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path, format="PNG")


# ==============================================================================
# 1. mc-ogv2-hosp-bed-iv.png (32x48, 2x3 tiles, floor)
#    Hospital Ward Electric Bed & IV Drip Stand
# ==============================================================================
def build_hosp_bed_iv() -> Canvas:
    cv = Canvas(32, 48)

    # Ground contact shadows (organic pads under casters & IV spider base)
    cv.rrect(2, 44, 8, 46, C("pavement", 0), cut=1)
    cv.rrect(16, 44, 22, 46, C("pavement", 0), cut=1)
    cv.hline(8, 16, 44, C("concrete", 0))
    cv.rrect(24, 43, 31, 45, C("pavement", 0), cut=1)

    # --- Electric Undercarriage & 4 Locking Casters (x=3..21, y=40..45) ---
    cv.hline(5, 19, 41, C("steel", 1))
    cv.hline(6, 18, 42, C("steel", 2))
    cv.hline(10, 14, 42, C("steel", 4))  # electric actuator cylinder
    cv.set(12, 41, C("teal", 3))

    for wx in (3, 18):
        # Caster housing + wheel + red brake lever
        cv.rect(wx, 41, wx + 3, 42, C("steel", 4))
        cv.set(wx, 41, C("cw", 5))
        cv.set(wx + 3, 42, C("steel", 2))
        cv.rect(wx + 1, 43, wx + 2, 45, C("kuro", 1))
        cv.set(wx + 1, 44, C("kuro", 3))
        cv.set(wx, 43, C("steel", 1))
        cv.set(wx + 3, 43, C("red", 4))  # locking brake tab

    # --- Sculpted Rounded Headboard (x=2..22, y=3..13) ---
    cv.hline(5, 19, 3, C("tile", 0))
    cv.hline(3, 21, 4, C("tile", 0))
    cv.hline(5, 19, 4, C("cw", 6))
    cv.set(4, 4, C("cw", 5))
    cv.set(20, 4, C("cw", 4))

    for y in range(5, 13):
        cv.set(2, y, C("tile", 0))
        cv.set(22, y, C("tile", 0))
        for x in range(3, 22):
            shade = 5 if x < 10 else (4 if x < 17 else 3)
            cv.set(x, y, C("cw", shade))
    # Inset blue medical bumper panel on headboard
    cv.rrect(4, 6, 20, 11, C("tile", 4), cut=1)
    cv.hline(5, 19, 6, C("tile", 6))
    for y in range(7, 11):
        for x in range(4, 21):
            if cv.get(x, y) != TRANSPARENT and (x not in (4, 20) or y not in (6, 11)):
                cv.set(x, y, C("tile", 5 if x < 11 else (4 if x < 17 else 3)))
    # Two ergonomic push-grip slots
    cv.hline(6, 9, 7, C("tile", 1))
    cv.hline(15, 18, 7, C("tile", 1))
    cv.hline(6, 9, 8, C("tile", 2))
    cv.hline(15, 18, 8, C("tile", 2))

    # --- Mattress Base & Crisp White Top Sheet (x=2..22, y=12..34) ---
    for y in range(12, 22):
        cv.set(2, y, C("tile", 1))
        cv.set(22, y, C("tile", 0))
        for x in range(3, 22):
            s = 5 if x < 9 else (4 if x < 17 else 3)
            cv.set(x, y, C("cw", s))

    # Plump Crisp White Pillow (x=5..19, y=9..15)
    cv.rrect(5, 9, 19, 15, C("cw", 5), cut=2)
    cv.hline(7, 17, 9, C("tile", 2))
    cv.hline(6, 15, 10, C("cw", 6))
    cv.hline(6, 13, 11, C("cw", 6))
    cv.hline(8, 16, 12, C("cw", 4))  # soft head indentation crease
    cv.hline(6, 18, 14, C("cw", 3))
    cv.hline(7, 17, 15, C("cw", 2))
    cv.set(5, 11, C("tile", 2))
    cv.set(5, 12, C("tile", 2))
    cv.set(19, 11, C("tile", 2))
    cv.set(19, 12, C("tile", 2))

    # Crisp Folded White Sheet Collar (y=19..21)
    cv.hline(3, 21, 19, C("cw", 6))
    cv.hline(3, 15, 20, C("cw", 6))
    cv.hline(16, 21, 20, C("cw", 5))
    cv.hline(3, 21, 21, C("cw", 2))  # shadow tuck under sheet fold

    # --- Folded Mint-Teal Hospital Blanket (x=2..22, y=22..34) ---
    for y in range(22, 34):
        cv.set(2, y, C("teal", 0))
        cv.set(22, y, C("teal", 0))
        cv.set(3, y, C("teal", 3))  # left draped edge
        cv.set(21, y, C("teal", 1))  # right draped shadow edge
        for x in range(4, 21):
            if x < 10:
                col = C("teal", 5) if (y in (22, 23, 27, 28) and x < 9) else C("teal", 4)
            elif x < 17:
                col = C("teal", 4)
            else:
                col = C("teal", 3)
            cv.set(x, y, col)
    # Subtle quilted blanket fold lines for organic cloth texture
    cv.hline(4, 19, 25, C("teal", 3))
    cv.hline(16, 20, 25, C("teal", 2))
    cv.hline(5, 18, 29, C("teal", 3))
    cv.hline(15, 20, 29, C("teal", 2))
    cv.hline(4, 13, 22, C("teal", 5))

    # --- Molded Side Safety Rails (x=1..3 and x=21..23, y=15..29) ---
    # Left guard rail
    cv.vline(1, 16, 28, C("steel", 1))
    cv.vline(2, 15, 28, C("cw", 5))
    cv.set(2, 15, C("cw", 6))
    cv.vline(3, 15, 17, C("cw", 6))
    cv.vline(3, 22, 24, C("cw", 4))
    cv.set(2, 20, C("steel", 3))  # gap between upper/lower rail bars
    cv.set(2, 21, C("blue", 4))   # rail release button
    cv.set(2, 28, C("steel", 3))
    # Right guard rail
    cv.vline(23, 16, 28, C("steel", 0))
    cv.vline(22, 15, 28, C("cw", 3))
    cv.set(22, 15, C("cw", 5))
    cv.vline(21, 15, 17, C("cw", 4))
    cv.vline(21, 22, 24, C("cw", 2))
    cv.set(22, 20, C("steel", 2))
    cv.set(22, 21, C("blue", 3))

    # --- Rounded Footboard & Hanging Clipboard Chart (x=2..22, y=33..40) ---
    # 3/4 Top rim of footboard
    cv.hline(3, 21, 33, C("tile", 1))
    cv.hline(3, 21, 34, C("cw", 6))
    cv.set(3, 34, C("cw", 5))
    cv.set(21, 34, C("cw", 4))
    cv.set(2, 34, C("tile", 0))
    cv.set(22, 34, C("tile", 0))

    # Front face of footboard
    for y in range(35, 41):
        if y == 40:
            cv.hline(3, 21, 40, C("tile", 0))
            continue
        cv.set(2, y, C("tile", 0))
        cv.set(22, y, C("tile", 0))
        for x in range(3, 22):
            cv.set(x, y, C("cw", 4 if x < 12 else (3 if x < 18 else 2)))

    # Inset blue medical strip on footboard
    cv.rrect(4, 36, 20, 39, C("tile", 4), cut=1)
    cv.hline(5, 19, 36, C("tile", 5))
    cv.hline(5, 19, 39, C("tile", 2))

    # Hanging Clipboard Medical Chart (x=9..15, y=34..40)
    cv.hline(11, 13, 34, C("steel", 6))  # chrome clip over footboard
    cv.rect(9, 35, 15, 40, C("cedar", 4))
    cv.vline(9, 35, 40, C("wood", 2))
    cv.vline(15, 35, 40, C("wood", 1))
    cv.hline(9, 15, 40, C("wood", 1))
    cv.hline(11, 13, 35, C("steel", 5))
    # Crisp white chart sheet on clipboard
    cv.rect(10, 36, 14, 39, C("cw", 6))
    cv.hline(10, 13, 36, C("blue", 4))
    cv.set(14, 36, C("red", 4))
    cv.hline(10, 13, 38, C("tile", 3))
    cv.hline(10, 12, 39, C("teal", 3))

    # ==========================================================================
    # Right Side (x=24..31, y=2..45): Tall Chrome IV Pole, Saline Bag & Monitor
    # ==========================================================================
    # 5-Star Wheeled Base (x=24..31, y=41..44)
    cv.line(27, 41, 24, 43, C("steel", 5))
    cv.line(28, 41, 31, 43, C("steel", 3))
    cv.hline(25, 30, 42, C("steel", 4))
    cv.set(27, 42, C("steel", 6))
    for cx in (24, 27, 31):
        cv.set(cx, 44, C("kuro", 1))
        cv.set(cx, 43, C("steel", 2))

    # Tall Chrome Pole (x=27..28, y=4..41)
    for y in range(4, 42):
        cv.set(27, y, C("cw", 6) if y % 5 == 0 else C("steel", 6))
        cv.set(28, y, C("steel", 2) if y > 26 else C("steel", 3))

    # Curved Dual-Hook Top Crossbar (x=24..31, y=2..5)
    cv.hline(25, 30, 3, C("steel", 6))
    cv.set(24, 3, C("steel", 5))
    cv.set(24, 4, C("steel", 3))
    cv.set(31, 3, C("steel", 4))
    cv.set(31, 4, C("steel", 2))
    cv.set(27, 2, C("cw", 6))
    cv.set(28, 2, C("steel", 4))

    # Hanging Clear Saline IV Bag on Left Hook (x=24..26, y=5..13)
    cv.set(25, 5, C("glass", 5))
    cv.rect(24, 6, 26, 12, C("glass", 4))
    cv.vline(24, 6, 12, C("glass", 6))  # bright clear edge
    cv.set(25, 6, C("cw", 6))           # top meniscus highlight
    cv.set(25, 7, C("glass", 6))
    cv.hline(24, 25, 9, C("cw", 6))     # white medical label
    cv.set(26, 9, C("blue", 4))
    cv.vline(26, 6, 12, C("glass", 2))  # shadow edge
    cv.hline(24, 26, 13, C("glass", 3))
    cv.set(25, 14, C("glass", 5))       # drip chamber
    cv.set(25, 15, C("glass", 3))
    # Delicate IV tubing curving toward patient bed
    cv.set(25, 16, C("glass", 5))
    cv.set(24, 17, C("glass", 4))
    cv.set(24, 18, C("tile", 5))

    # Secondary Small Drip Bottle on Right Hook (x=29..31, y=5..10)
    cv.set(30, 5, C("teal", 4))
    cv.rect(29, 6, 31, 9, C("glass", 5))
    cv.set(29, 6, C("cw", 6))
    cv.vline(31, 6, 9, C("glass", 2))
    cv.set(30, 10, C("glass", 3))

    # Compact Bedside Vitals Monitor Mounted on Pole (x=24..31, y=19..27)
    cv.hline(25, 30, 19, C("cw", 5))  # 3/4 top bezel
    cv.rrect(24, 20, 31, 27, C("tile", 0), cut=1)
    cv.hline(25, 30, 20, C("cw", 4))
    cv.vline(24, 21, 26, C("cw", 4))
    cv.vline(31, 21, 26, C("steel", 2))
    cv.hline(25, 30, 26, C("cw", 3))
    # Dark ECG Screen (x=25..30, y=21..25)
    cv.rect(25, 21, 30, 25, C("kuro", 0))
    cv.hline(25, 30, 25, C("foliage", 1))
    # Glowing Green ECG Heartbeat Waveform (foliage[5..6])
    cv.set(25, 23, C("foliage", 5))
    cv.set(26, 23, C("foliage", 5))
    cv.set(27, 21, C("foliage", 6))  # R-wave spike!
    cv.set(27, 22, C("foliage", 5))
    cv.set(28, 24, C("foliage", 4))  # S-wave dip
    cv.set(29, 23, C("foliage", 5))
    cv.set(30, 23, C("foliage", 6))
    # SpO2 cyan readout pixel & status buttons
    cv.set(30, 21, C("glass", 5))
    cv.set(26, 26, C("foliage", 5))
    cv.set(29, 26, C("red", 4))

    return cv


# ==============================================================================
# 2. mc-ogv2-hosp-exam-desk.png (48x32, 3x2 tiles, floor)
#    Doctor's Consultation Desk & X-Ray Lightbox
# ==============================================================================
def build_hosp_exam_desk() -> Canvas:
    cv = Canvas(48, 32)

    # Soft floor contact shadows (under left drawer return, main desk legs & front stool)
    cv.rrect(3, 26, 15, 28, C("pavement", 0), cut=1)
    cv.rrect(15, 25, 44, 27, C("concrete", 0), cut=1)
    cv.rrect(39, 26, 45, 28, C("pavement", 0), cut=1)
    cv.rrect(16, 29, 26, 31, C("pavement", 0), cut=1)

    # --- Doctor's Ergonomic High-Back Chair Behind Desk (x=20..30, y=2..12) ---
    cv.rrect(21, 2, 29, 11, C("navy", 0), cut=2)
    cv.hline(23, 27, 2, C("steel", 5))  # top chrome accent
    for y in range(3, 11):
        for x in range(22, 29):
            if y == 3:
                cv.set(x, y, C("tile", 5 if x < 26 else 4))
            else:
                sh = 3 if x < 25 else (2 if x < 27 else 1)
                cv.set(x, y, C("navy", sh))
    # Quilted headrest seam & armrests
    cv.hline(23, 27, 5, C("navy", 1))
    cv.hline(23, 26, 6, C("blue", 3))
    cv.rect(20, 9, 21, 11, C("kuro", 2))
    cv.set(20, 9, C("kuro", 4))
    cv.rect(29, 9, 30, 11, C("kuro", 1))
    cv.set(30, 9, C("kuro", 3))

    # --- Glowing Chest X-Ray Lightbox Viewer (x=2..15, y=1..12) ---
    cv.rrect(2, 1, 15, 11, C("tile", 0), cut=1)
    cv.hline(3, 14, 1, C("cw", 5))  # 3/4 top edge of viewer housing
    cv.vline(2, 2, 10, C("cw", 4))
    cv.vline(15, 2, 10, C("steel", 2))
    # Glowing cyan-white backlit border
    cv.rect(3, 2, 14, 10, C("glass", 6))
    cv.hline(3, 14, 10, C("glass", 4))
    # Dark X-Ray Film (x=4..13, y=3..9) with Ribcage & Spine Silhouette!
    cv.rect(4, 3, 13, 9, C("navy", 0))
    # Lung fields
    cv.rect(5, 4, 7, 8, C("glass", 1))
    cv.rect(10, 4, 12, 8, C("glass", 1))
    # Bright central spine + clavicles
    cv.vline(8, 3, 9, C("glass", 6))
    cv.vline(9, 3, 9, C("glass", 5))
    cv.set(8, 4, C("cw", 6))
    cv.hline(5, 7, 3, C("glass", 4))
    cv.hline(10, 12, 3, C("glass", 4))
    # Curved rib pairs!
    for ry in (5, 7):
        cv.hline(5, 7, ry, C("glass", 5))
        cv.set(5, ry + 1, C("glass", 3))
        cv.hline(10, 12, ry, C("glass", 5))
        cv.set(12, ry + 1, C("glass", 3))
    cv.hline(6, 7, 9, C("glass", 4))
    cv.hline(10, 11, 9, C("glass", 4))
    # Subtle cardiac silhouette
    cv.set(9, 7, C("glass", 3))
    cv.set(10, 7, C("navy", 2))
    # Support stanchion connecting lightbox to desk return
    cv.rect(7, 11, 10, 12, C("steel", 3))
    cv.set(8, 11, C("steel", 5))

    # --- L-Curved Medical Consultation Desk (x=2..45, y=11..27) ---
    # Left Drawer Pedestal Front & Side (x=3..14, y=19..27)
    cv.rrect(3, 19, 14, 27, C("tile", 0), cut=1)
    for y in range(20, 26):
        for x in range(4, 14):
            cv.set(x, y, C("cw", 4 if x < 9 else (3 if x < 12 else 2)))
    cv.hline(5, 12, 22, C("tile", 2))   # drawer divider
    cv.hline(7, 10, 21, C("steel", 5))  # top drawer pull
    cv.hline(7, 10, 24, C("steel", 5))  # bottom drawer pull
    cv.hline(4, 13, 26, C("steel", 1))  # recessed plinth

    # Main Desk Front Modesty Panel & Side Legs (x=14..44, y=18..27)
    # Right side curved support panel (x=40..44, y=18..27)
    cv.rrect(40, 18, 44, 27, C("tile", 0), cut=1)
    for y in range(19, 26):
        for x in range(41, 44):
            cv.set(x, y, C("cw", 4 if x == 41 else (3 if x == 42 else 2)))
    cv.hline(41, 43, 26, C("steel", 4))  # chrome foot glide

    # Recessed Blue-Teal Medical Modesty Panel (x=14..40, y=18..25)
    cv.rect(14, 18, 40, 25, C("tile", 0))
    cv.hline(15, 39, 19, C("tile", 2))  # deep overhang shadow under tabletop
    for y in range(20, 25):
        for x in range(15, 40):
            if y == 22:
                cv.set(x, y, C("teal", 4 if x < 30 else 3))  # signature medical teal band
            else:
                cv.set(x, y, C("tile", 5 if (y == 20 and x < 28) else (4 if x < 32 else 3)))

    # Organic L-Curved Tabletop Plane (main x=12..45, y=11..18 + left wing x=2..16, y=12..20)
    # Main span
    cv.rrect(12, 11, 45, 18, C("tile", 1), cut=2)
    for y in range(12, 18):
        for x in range(13, 45):
            if cv.get(x, y) != TRANSPARENT or (13 <= x <= 44 and 12 <= y <= 17):
                dx_edge = min(x - 12, 45 - x) + min(y - 11, 18 - y)
                if dx_edge < 2:
                    continue
                sh = 5 if (x < 30 and y < 16) else 4
                cv.set(x, y, C("cw", sh))
    # Left L-return wing seamlessly joined
    cv.rrect(2, 12, 17, 20, C("tile", 1), cut=2)
    for y in range(13, 20):
        for x in range(3, 17):
            dx_edge = min(x - 2, 17 - x) + min(y - 12, 20 - y)
            if dx_edge < 2:
                continue
            cv.set(x, y, C("cw", 5 if x < 12 else 4))
    # Smooth inner curve transition (x=15..18, y=18..20) & bright specular rims
    cv.hline(4, 15, 19, C("cw", 6))
    cv.hline(16, 43, 17, C("cw", 6))
    cv.hline(4, 15, 20, C("tile", 2))
    cv.hline(16, 43, 18, C("tile", 2))
    cv.vline(3, 14, 18, C("cw", 6))
    cv.hline(14, 30, 12, C("cw", 6))

    # --- Props on Desk Top ---
    # 1. Hand Sanitizer Pump Bottle on Left Wing (x=5..8, y=13..18)
    cv.rect(5, 15, 8, 18, C("glass", 4))
    cv.vline(5, 15, 18, C("glass", 6))
    cv.set(6, 16, C("cw", 6))  # label
    cv.set(7, 16, C("teal", 4))
    cv.hline(6, 7, 14, C("cw", 5))
    cv.hline(5, 7, 13, C("cw", 6))  # pump nozzle

    # 2. Stethoscope (x=14..20, y=13..17)
    cv.set(15, 13, C("steel", 6))  # binaural earpieces
    cv.set(17, 13, C("steel", 6))
    cv.set(15, 14, C("steel", 4))
    cv.set(17, 14, C("steel", 4))
    cv.set(16, 15, C("navy", 1))   # Y-tubing
    cv.set(15, 16, C("navy", 0))
    cv.set(16, 17, C("navy", 1))
    cv.set(17, 17, C("navy", 0))
    cv.set(18, 16, C("navy", 2))
    # Gleaming silver chestpiece diaphragm
    cv.rect(19, 15, 20, 16, C("steel", 5))
    cv.set(19, 15, C("cw", 6))
    cv.set(20, 16, C("steel", 2))

    # 3. Desk Blotter + Prescription Pad & Pen (x=21..28, y=13..17)
    cv.rect(21, 13, 28, 17, C("tile", 2))
    cv.hline(21, 28, 13, C("tile", 3))
    # Prescription pad
    cv.rect(22, 14, 25, 16, C("cw", 6))
    cv.hline(22, 25, 14, C("blue", 4))  # Rx header
    cv.set(23, 15, C("tile", 3))
    cv.set(25, 16, C("red", 4))         # doctor's seal stamp!
    # Pen
    cv.line(27, 14, 26, 16, C("blue", 4))
    cv.set(27, 14, C("cw", 6))

    # 4. Dual EMR Chart Monitors + Stand + Keyboard (x=29..44, y=4..16)
    # Dual-arm stand base on desk
    cv.rect(35, 12, 38, 14, C("steel", 3))
    cv.hline(34, 39, 14, C("steel", 4))
    cv.set(36, 13, C("steel", 6))
    # Compact white/gray medical keyboard
    cv.rect(29, 14, 33, 16, C("cw", 3))
    cv.hline(29, 33, 14, C("cw", 5))
    cv.hline(30, 32, 15, C("steel", 3))

    # Left EMR Monitor (x=29..36, y=5..12) — bright clinical chart screen
    cv.rrect(29, 5, 36, 12, C("kuro", 1), cut=1)
    cv.hline(30, 35, 5, C("kuro", 4))
    cv.rect(30, 6, 35, 11, C("cw", 6))
    cv.hline(30, 35, 6, C("blue", 4))   # EMR app bar
    cv.vline(30, 7, 11, C("teal", 4))   # sidebar
    cv.hline(32, 34, 8, C("tile", 3))
    cv.hline(32, 35, 10, C("foliage", 4))

    # Right Diagnostic Scan Monitor (x=37..44, y=4..12) — angled inward
    cv.rrect(37, 4, 44, 12, C("kuro", 0), cut=1)
    cv.hline(38, 43, 4, C("kuro", 3))
    cv.rect(38, 5, 43, 11, C("navy", 0))
    # Glowing circular CT slice & vitals bar on right screen
    cv.rect(39, 6, 41, 9, C("glass", 4))
    cv.set(40, 7, C("cw", 6))
    cv.set(40, 8, C("glass", 6))
    cv.vline(42, 6, 10, C("foliage", 5))
    cv.set(42, 9, C("orange", 4))

    # --- Round Blue Patient Stool in Front (x=17..26, y=20..30) ---
    # 5-spoke chrome star base & casters (y=28..30)
    cv.line(21, 28, 17, 29, C("steel", 5))
    cv.line(22, 28, 26, 29, C("steel", 3))
    cv.hline(18, 25, 29, C("steel", 4))
    for sx in (17, 21, 26):
        cv.set(sx, 30, C("kuro", 1))
    # Chrome pneumatic cylinder post
    cv.vline(21, 25, 28, C("steel", 6))
    cv.vline(22, 25, 28, C("steel", 2))
    # Plush Round Blue Cushion (x=18..25, y=20..24)
    cv.rrect(18, 20, 25, 24, C("navy", 0), cut=1)
    cv.hline(19, 24, 20, C("blue", 5))
    cv.set(20, 20, C("cw", 6))
    cv.hline(19, 24, 21, C("blue", 4))
    cv.set(19, 21, C("blue", 5))
    cv.hline(19, 24, 22, C("blue", 3))
    cv.hline(19, 24, 23, C("blue", 2))  # side rim depth

    return cv


# ==============================================================================
# 3. mc-ogv2-pharm-counter.png (48x32, 3x2 tiles, wall)
#    Korean Pharmacy Dispensing Counter (약국 조제·복약지도 카운터)
# ==============================================================================
def build_pharm_counter() -> Canvas:
    cv = Canvas(48, 32)

    # Soft grounded shadow along base
    cv.rrect(2, 30, 45, 31, C("pavement", 0), cut=1)

    # --- Back Apothecary Multi-Shelf Medicine Wall (x=2..45, y=2..15) ---
    cv.rrect(2, 2, 45, 15, C("tile", 0), cut=1)
    # 3/4 Top edge of shelving cabinet
    cv.hline(3, 44, 2, C("cw", 5))
    cv.hline(3, 44, 3, C("cw", 4))
    # Frame uprights & shelf dividers
    for x in (3, 17, 30, 44):
        cv.vline(x, 3, 14, C("cw", 4 if x < 30 else 3))
    # Dark recessed apothecary interior (3 bays x 2 shelf tiers)
    for bx1, bx2 in ((4, 16), (18, 29), (31, 43)):
        cv.rect(bx1, 4, bx2, 7, C("tile", 1))
        cv.hline(bx1, bx2, 4, C("tile", 0))
        cv.hline(bx1, bx2, 8, C("cw", 4))  # middle shelf board
        cv.rect(bx1, 9, bx2, 13, C("tile", 1))
        cv.hline(bx1, bx2, 9, C("tile", 0))

    # Helper for crisp jewel-toned apothecary bottles/boxes on shelves
    def bottle(x: int, y_bot: int, h: int, ramp: str, cap: RGBA, label: bool = True) -> None:
        y_top = y_bot - h + 1
        cv.set(x, y_top, cap)
        cv.set(x + 1, y_top, cap)
        for yy in range(y_top + 1, y_bot + 1):
            cv.set(x, yy, C(ramp, 4))
            cv.set(x + 1, yy, C(ramp, 2))
        if label and h >= 3:
            cv.set(x, y_bot - 1, C("cw", 6))

    # Populate Top Shelf Tier (y_bot = 7)
    bottle(5, 7, 3, "orange", C("cw", 6))
    bottle(8, 7, 3, "blue", C("cw", 5))
    bottle(11, 7, 3, "foliage", C("cw", 6))
    bottle(14, 7, 3, "cw", C("teal", 4), label=False)
    cv.set(14, 6, C("red", 4))

    bottle(19, 7, 3, "teal", C("cw", 6))
    bottle(28, 7, 3, "pink", C("cw", 6))

    bottle(32, 7, 3, "cw", C("blue", 4), label=False)
    cv.set(32, 6, C("blue", 4))
    bottle(35, 7, 3, "orange", C("yellow", 5))
    bottle(38, 7, 3, "foliage", C("cw", 6))
    bottle(41, 7, 3, "red", C("cw", 6))

    # Populate Second Shelf Tier (y_bot = 13)
    bottle(5, 13, 4, "foliage", C("cw", 6))
    bottle(8, 13, 3, "orange", C("cw", 5))
    bottle(11, 13, 4, "blue", C("cw", 6))
    bottle(14, 13, 3, "pink", C("cw", 5))

    bottle(19, 13, 4, "cw", C("foliage", 4), label=False)
    bottle(22, 13, 3, "teal", C("cw", 6))
    bottle(26, 13, 4, "orange", C("cw", 6))

    bottle(32, 13, 4, "blue", C("cw", 6))
    bottle(35, 13, 3, "red", C("cw", 5))
    bottle(38, 13, 4, "teal", C("cw", 6))
    bottle(41, 13, 3, "yellow", C("orange", 3))

    # --- Raised Korean Pharmacy Green Cross Badge on Upper Header (x=20..27, y=0..6) ---
    cv.rrect(20, 0, 27, 6, C("foliage", 1), cut=1)
    cv.rrect(21, 1, 26, 5, C("cw", 6), cut=1)
    # Vivid 3D Green Cross (+)
    cv.vline(23, 1, 5, C("foliage", 5))
    cv.vline(24, 1, 5, C("foliage", 4))
    cv.hline(22, 25, 3, C("foliage", 5))
    cv.set(23, 2, C("foliage", 6))
    cv.set(22, 3, C("foliage", 6))
    cv.set(25, 3, C("green", 3))

    # --- Glass Consultation Partition with Pass-Through Slot (x=13..35, y=7..16) ---
    # Translucent cyan-tinted glass shield over center bay (preserving subtle bottle silhouettes)
    for y in range(8, 16):
        for x in range(14, 35):
            # Leave arched pass-through dispensing slot open at x=17..23, y=13..16!
            if 17 <= x <= 23 and y >= 13:
                continue
            if 18 <= x <= 22 and y == 12:
                continue
            cv.set(x, y, C("glass", 5 if (x + y) % 5 != 0 else 4))

    # Specular diagonal glass glare streaks
    cv.line(15, 11, 17, 9, C("cw", 6))
    cv.line(27, 12, 30, 9, C("cw", 6))
    cv.line(29, 13, 31, 11, C("glass", 6))

    # Polished glass arch rim around pass-through slot (x=17..23, y=12..15)
    cv.hline(18, 22, 12, C("cw", 6))
    cv.vline(17, 13, 15, C("glass", 6))
    cv.vline(23, 13, 15, C("glass", 6))

    # Aluminum partition posts & top rail
    cv.hline(13, 35, 7, C("steel", 5))
    cv.hline(14, 24, 7, C("cw", 6))
    for px in (13, 25, 35):
        cv.vline(px, 7, 16, C("steel", 4 if px < 35 else 3))
        if px == 13:
            cv.vline(px, 8, 15, C("steel", 5))

    # --- 3/4 Counter Top Plane (x=1..46, y=15..19) ---
    cv.rrect(1, 15, 46, 19, C("tile", 1), cut=1)
    for y in range(15, 19):
        for x in range(2, 46):
            cv.set(x, y, C("cw", 5 if x < 34 else 4))
    cv.hline(2, 45, 18, C("cw", 6))    # crisp 3/4 front highlight rim
    cv.hline(2, 45, 19, C("tile", 2))  # front slab lip

    # Re-open pass-through slot bottom tray cleanly on counter
    cv.rect(17, 15, 23, 17, C("cw", 4))
    cv.vline(13, 15, 16, C("steel", 4))
    cv.vline(25, 15, 16, C("steel", 4))
    cv.vline(35, 15, 16, C("steel", 3))

    # --- Countertop Pharmacy Props ---
    # Left (x=3..11, y=12..17): Stacked Vitamin-C & Cold Medicine Display Boxes
    # Yellow/Orange Vitamin C box
    cv.rect(3, 13, 7, 17, C("orange", 4))
    cv.hline(3, 7, 13, C("yellow", 5))
    cv.vline(7, 14, 17, C("orange", 2))
    cv.hline(4, 6, 15, C("cw", 6))
    cv.set(5, 16, C("red", 4))
    # Green/Blue OTC box next to it
    cv.rect(8, 14, 11, 17, C("foliage", 4))
    cv.hline(8, 11, 14, C("foliage", 6))
    cv.vline(11, 15, 17, C("foliage", 2))
    cv.hline(9, 10, 16, C("cw", 6))

    # Center Pass-Through Slot (x=16..24, y=15..18): Paper Medicine Envelopes (약봉투) & Pill Pack
    cv.rect(17, 15, 20, 17, C("cw", 6))
    cv.hline(17, 20, 15, C("blue", 4))   # pharmacy printed envelope header
    cv.set(18, 16, C("teal", 4))
    cv.rect(21, 16, 23, 17, C("cream", 6))
    cv.set(21, 16, C("pink", 4))         # blister pill pack!
    cv.set(22, 16, C("steel", 5))

    # Right (x=37..45, y=11..17): Pharmacy POS Terminal + Amber Tonic Bottle Case
    cv.rrect(37, 11, 41, 16, C("kuro", 1), cut=1)
    cv.rect(38, 12, 40, 14, C("glass", 5))
    cv.set(38, 12, C("cw", 6))
    cv.hline(38, 40, 16, C("steel", 4))
    # Amber tonic bottles in white display tray
    cv.rect(42, 15, 45, 17, C("cw", 4))
    cv.set(43, 13, C("yellow", 5))
    cv.set(43, 14, C("orange", 4))
    cv.set(44, 13, C("yellow", 5))
    cv.set(44, 14, C("orange", 3))

    # --- Counter Front Architectural Face (x=2..45, y=20..30) ---
    cv.rect(2, 20, 45, 29, C("tile", 0))
    # Signature Korean Pharmacy Mint-Green Accent Band (y=20..21)
    cv.hline(3, 44, 20, C("foliage", 5))
    cv.hline(3, 30, 20, C("foliage", 6))
    cv.hline(3, 44, 21, C("teal", 4))

    # Clean White Front Cabinet Panels (y=22..28)
    for y in range(22, 29):
        for x in range(3, 45):
            cv.set(x, y, C("cw", 4 if x < 30 else 3))

    # Three Recessed Decorative Panels
    for px1, px2 in ((4, 14), (16, 30), (32, 43)):
        cv.rect(px1, 23, px2, 27, C("cw", 5 if px1 < 32 else 4))
        cv.hline(px1, px2, 27, C("cw", 2))
        cv.vline(px2, 23, 27, C("cw", 2))

    # Secondary Green Cross Badge on Left Front Panel (x=7..11, y=23..27)
    cv.vline(9, 23, 27, C("foliage", 5))
    cv.hline(7, 11, 25, C("foliage", 5))
    cv.set(9, 24, C("foliage", 6))
    cv.set(8, 25, C("foliage", 6))

    # Subtle teal horizontal stripe on middle/right panels
    cv.hline(18, 28, 25, C("teal", 4))
    cv.hline(34, 41, 25, C("teal", 3))

    # Dark Recessed Kickplate Plinth (y=29..30)
    cv.hline(3, 44, 29, C("steel", 1))
    cv.hline(4, 43, 30, C("kuro", 1))

    return cv


# ==============================================================================
# 4. mc-ogv2-hosp-ct-scanner.png (48x48, 3x3 tiles, floor)
#    Hospital CT / MRI Ring Gantry Scanner
# ==============================================================================
def build_hosp_ct_scanner() -> Canvas:
    cv = Canvas(48, 48)

    # Grounded shadows for flared gantry base + front motorized table pedestal
    cv.rrect(8, 34, 39, 37, C("pavement", 0), cut=2)
    cv.rrect(15, 44, 32, 47, C("pavement", 0), cut=2)
    cv.rrect(17, 45, 30, 46, C("concrete", 0), cut=1)

    # --- Flared Gantry Base Pedestal Shroud (x=9..38, y=30..36) ---
    cv.rrect(9, 30, 38, 36, C("tile", 0), cut=2)
    for y in range(31, 36):
        for x in range(10, 38):
            if cv.get(x, y) != TRANSPARENT:
                cv.set(x, y, C("tile", 3 if x < 24 else 2))
    cv.hline(11, 36, 35, C("steel", 1))

    # --- Large Sculpted Circular/Octagonal Torus Gantry (x=4..43, y=2..34) ---
    # 1) 3/4 Rear/Top Arch Crown (shifted north by 3px so top curved depth reads clearly!)
    cx, cy_front, cy_top = 23.5, 19.5, 16.2
    for y in range(2, 22):
        for x in range(4, 44):
            nx = (x - cx) / 18.8
            ny = (y - cy_top) / 14.2
            # Gentle superellipse blend (octagonal-circular medical housing)
            r = (abs(nx) ** 2.3 + abs(ny) ** 2.3) ** (1.0 / 2.3)
            if r <= 1.0:
                if r > 0.93:
                    cv.set(x, y, C("tile", 1) if x > cx else C("tile", 2))
                else:
                    # Bright top-left lit crown
                    lit = -0.55 * nx - 0.75 * ny
                    if lit > 0.42:
                        cv.set(x, y, C("cw", 6))
                    elif lit > 0.12:
                        cv.set(x, y, C("cw", 5))
                    else:
                        cv.set(x, y, C("cw", 4))

    # 2) Broad Front Torus Face + Concave Bore Funnel + Deep Dark Circular Bore
    for y in range(5, 35):
        for x in range(4, 44):
            nx = (x - cx) / 19.2
            ny = (y - cy_front) / 15.6
            r_outer = (abs(nx) ** 2.35 + abs(ny) ** 2.35) ** (1.0 / 2.35)
            r_circ = math.hypot((x - cx) / 1.04, (y - cy_front) / 0.98)

            if r_outer > 1.0:
                continue

            # Outer boundary contour of front torus face (including crisp step seam over top arch)
            if r_outer > 0.935:
                if y < 12 and abs(nx) < 0.75:
                    # Subtle blue-gray architectural seam between 3/4 top arch and front ring face!
                    cv.set(x, y, C("tile", 4) if x < cx else C("tile", 3))
                else:
                    cv.set(x, y, C("tile", 0) if (x > cx or y > cy_front + 4) else C("tile", 1))
                continue

            # Deep Dark Circular Bore Interior (r_circ < 7.8)
            if r_circ < 7.8:
                if r_circ > 6.5:
                    # Detector ring inside bore
                    cv.set(x, y, C("glass", 2) if y < cy_front - 2 else C("glass", 1))
                elif r_circ > 4.6:
                    cv.set(x, y, C("glass", 0))
                else:
                    cv.set(x, y, C("navy", 0))
                continue

            # Concave Inner Bore Funnel Bevel (7.8 <= r_circ < 11.2)
            if r_circ < 11.2:
                if abs(r_circ - 11.2) < 0.75:
                    cv.set(x, y, C("tile", 3) if (x < cx and y < cy_front) else C("cw", 5))
                else:
                    # Concave shading: bottom-right catches top-left light!
                    concave_lit = 0.6 * nx + 0.7 * ny
                    if concave_lit > 0.22:
                        cv.set(x, y, C("cw", 5))
                    elif concave_lit > -0.05:
                        cv.set(x, y, C("cw", 4))
                    elif concave_lit > -0.28:
                        cv.set(x, y, C("tile", 5))
                    else:
                        cv.set(x, y, C("tile", 3))
                continue

            # Signature Curved Teal/Blue Diagnostic Side Trim Arcs on Torus Flanks!
            if 0.74 <= r_outer <= 0.87 and abs(ny) < 0.62 and abs(nx) > 0.56:
                if nx < 0:
                    cv.set(x, y, C("teal", 5 if ny < 0 else 4))
                else:
                    cv.set(x, y, C("teal", 4 if ny < -0.15 else 3))
                continue

            # Smooth Convex Radial-Lit White Housing
            convex_lit = -0.6 * nx - 0.7 * ny
            if convex_lit > 0.48:
                cv.set(x, y, C("cw", 6))
            elif convex_lit > 0.18:
                cv.set(x, y, C("cw", 5))
            elif convex_lit > -0.15:
                cv.set(x, y, C("cw", 4))
            elif convex_lit > -0.45:
                cv.set(x, y, C("cw", 3))
            else:
                cv.set(x, y, C("cw", 2))

    # Gantry Operator Mini Touch Panel & Status Readout on Upper-Left Shoulder (x=10..13, y=13..17)
    cv.rect(10, 13, 12, 16, C("kuro", 1))
    cv.set(10, 14, C("glass", 5))
    cv.set(11, 14, C("foliage", 5))
    cv.set(11, 16, C("orange", 4))
    # Symmetrical digital gantry tilt readout at top-center of ring (x=22..25, y=8..9)
    cv.rect(22, 8, 25, 9, C("kuro", 1))
    cv.set(23, 8, C("glass", 5))
    cv.set(24, 8, C("foliage", 5))

    # Laser Alignment Emitter Ticks inside Dark Bore (top & sides)
    cv.vline(23, 12, 15, C("red", 5))
    cv.vline(24, 12, 14, C("red", 4))
    cv.hline(16, 18, 19, C("red", 4))
    cv.hline(29, 31, 19, C("red", 4))
    cv.set(23, 16, C("glass", 5))  # bore center reticle glow

    # --- Motorized Cushioned Patient Table Extending Forward (x=15..32, y=19..45) ---
    # 1) Telescopic Motorized Pedestal Base (x=17..30, y=39..45)
    cv.rrect(17, 39, 30, 45, C("tile", 0), cut=1)
    for y in range(40, 44):
        rib = (y % 2 == 0)
        for x in range(18, 30):
            if x < 24:
                cv.set(x, y, C("steel", 4 if rib else 2))
            else:
                cv.set(x, y, C("steel", 3 if rib else 1))
    # Flared white/steel foot trim
    cv.hline(18, 29, 44, C("cw", 4))
    cv.hline(24, 29, 44, C("cw", 3))

    # 2) Sculpted White Cradle Side Rails & Rounded Front Nose (x=15..32, y=21..40)
    cv.rrect(15, 21, 32, 40, C("tile", 1), cut=2)
    for y in range(22, 40):
        for x in range(15, 33):
            if cv.get(x, y) == C("tile", 1):
                continue
        cv.set(15, y, C("tile", 1))
        cv.set(32, y, C("tile", 0))
        cv.set(16, y, C("cw", 6 if y < 34 else 5))
        cv.set(31, y, C("cw", 3))
    # Front nose bevel (y=38..40)
    cv.hline(17, 30, 38, C("cw", 6))
    cv.hline(17, 25, 39, C("tile", 4))
    cv.hline(26, 30, 39, C("tile", 3))
    cv.set(20, 39, C("foliage", 5))  # table ready green indicator
    cv.hline(17, 30, 40, C("tile", 0))

    # 3) Head Immobilization Cradle inside Bore Mouth (x=18..29, y=19..24)
    cv.rrect(18, 19, 29, 24, C("cw", 5), cut=1)
    cv.rect(20, 19, 27, 23, C("teal", 3))
    cv.rect(21, 20, 26, 22, C("cw", 6))
    # Vivid Red Laser Alignment Crosshair Projected Across Head Cradle!
    cv.hline(18, 29, 21, C("red", 4))
    cv.hline(22, 25, 21, C("red", 5))
    cv.set(23, 21, C("orange", 5))

    # 4) Cushioned Mint-Teal Patient Couch Top (x=17..30, y=24..37)
    for y in range(24, 38):
        for x in range(17, 31):
            if x == 17:
                cv.set(x, y, C("teal", 4))
            elif x < 22:
                cv.set(x, y, C("teal", 5))
            elif x < 28:
                cv.set(x, y, C("teal", 4))
            elif x == 28 or x == 29:
                cv.set(x, y, C("teal", 3))
            else:
                cv.set(x, y, C("teal", 2))
    # Ergonomic cushion segment seams
    cv.hline(18, 29, 28, C("teal", 3))
    cv.hline(18, 29, 34, C("teal", 3))
    # Patient Immobilization Strap + Silver Buckle (y=30..31)
    cv.hline(16, 31, 30, C("kuro", 2))
    cv.hline(16, 31, 31, C("kuro", 1))
    cv.rect(23, 30, 24, 31, C("steel", 5))

    return cv


# ==============================================================================
# 5. mc-ogv2-subway-gates.png (48x32, 3x2 tiles, floor)
#    Seoul Metro 3-Aisle T-Money Turnstile Gates (지하철 교통카드 자동 개찰구)
# ==============================================================================
def build_subway_gates() -> Canvas:
    cv = Canvas(48, 32)

    pedestals = [2, 15, 28, 41]   # 4 pedestals, each 6px wide (x..x+5)
    aisles = [8, 21, 34]          # 3 aisles, each 7px wide (ax..ax+6)

    # --- Retractable Glass Flap Paddles Across the 3 Aisles (y=13..23) ---
    # Drawn first so sculpted pedestals cleanly overlap hinge edges
    for ai, ax in enumerate(aisles):
        # Left paddle (ax..ax+2) and Right paddle (ax+4..ax+6), 1px gap at ax+3!
        for side, sx1, sx2 in (("L", ax, ax + 2), ("R", ax + 4, ax + 6)):
            for x in range(sx1, sx2 + 1):
                # Angled 3/4 trapezoidal wing profile
                dist_center = abs(x - (ax + 3))
                y_top = 13 if dist_center >= 2 else 14
                y_bot = 22 if dist_center >= 2 else 23
                for y in range(y_top, y_bot + 1):
                    if y == y_top:
                        cv.set(x, y, C("cw", 6) if side == "L" else C("glass", 6))
                    elif y in (17, 18):
                        # Vivid red Seoul Metro safety stripe across glass paddle!
                        cv.set(x, y, C("red", 5 if y == 17 else 4))
                    elif y == y_bot:
                        cv.set(x, y, C("glass", 2))
                    else:
                        cv.set(x, y, C("glass", 5 if y < 17 else 4))
            # Crisp inner vertical safety edge next to the 1px split
            inner_x = ax + 2 if side == "L" else ax + 4
            cv.set(inner_x, 14, C("cw", 6))

        # Subtle cast shadow from left pedestal onto aisle floor entry (non-boxy!)
        cv.hline(ax, ax + 1, 28, C("pavement", 0))

    # --- 4 Sculpted Rounded Brushed-Stainless Gate Pedestals ---
    for pi, px in enumerate(pedestals):
        # Grounded contact shadow pad under each pedestal
        cv.rrect(px, 28, px + 5, 30, C("pavement", 0), cut=1)

        # Capsule-rounded top silhouette (y=4..5)
        cv.hline(px + 1, px + 4, 4, C("steel", 1))
        cv.hline(px + 1, px + 4, 5, C("steel", 6))
        cv.set(px + 1, 5, C("cw", 6))
        cv.set(px + 4, 5, C("steel", 4))

        # 3/4 Top Angled Black-Glass Reader Deck (y=6..14)
        for y in range(6, 15):
            cv.set(px, y, C("steel", 5 if y < 11 else 4))     # left brushed stainless rim
            cv.set(px + 5, y, C("steel", 1))                  # right dark stainless rim
            for ix in range(px + 1, px + 5):
                cv.set(ix, y, C("kuro", 1 if ix < px + 3 else 0))

        # Upper Mini Fare LCD Screen on Angled Deck (y=7..8)
        cv.hline(px + 1, px + 4, 7, C("navy", 2))
        cv.set(px + 2, 7, C("glass", 5))
        cv.set(px + 3, 7, C("cw", 5))
        cv.hline(px + 1, px + 4, 8, C("kuro", 2))

        # Glowing Blue T-Money Contactless Card Pad (y=10..13)
        cv.rect(px + 1, 10, px + 4, 13, C("blue", 4))
        cv.hline(px + 1, px + 3, 10, C("blue", 5))
        cv.set(px + 2, 11, C("cw", 6))     # contactless RFID wave highlight!
        cv.set(px + 3, 12, C("glass", 6))
        cv.hline(px + 1, px + 4, 13, C("blue", 3))

        # Sculpted Bullnose Front Shoulder Ridge (y=15)
        cv.set(px, 15, C("steel", 3))
        cv.set(px + 1, 15, C("cw", 6))
        cv.set(px + 2, 15, C("steel", 6))
        cv.set(px + 3, 15, C("steel", 5))
        cv.set(px + 4, 15, C("steel", 4))
        cv.set(px + 5, 15, C("steel", 1))

        # Cylindrical Brushed-Stainless Front Column (y=16..26)
        for y in range(16, 27):
            cv.set(px, y, C("steel", 2))
            cv.set(px + 1, y, C("steel", 6 if y < 22 else 5))
            cv.set(px + 2, y, C("steel", 5 if y < 23 else 4))
            cv.set(px + 3, y, C("steel", 4 if y < 24 else 3))
            cv.set(px + 4, y, C("steel", 2))
            cv.set(px + 5, y, C("steel", 0))

        # Recessed Dark Front Direction Indicator Window (px+1..px+4, y=18..23)
        cv.rect(px + 1, 18, px + 4, 23, C("kuro", 0))
        cv.hline(px + 1, px + 4, 18, C("kuro", 2))
        if pi < 3:
            # Glowing Green Entry Arrow LED (foliage[5..6])
            cv.vline(px + 2, 19, 22, C("foliage", 6))
            cv.vline(px + 3, 19, 22, C("foliage", 5))
            cv.set(px + 1, 21, C("foliage", 5))
            cv.set(px + 4, 21, C("foliage", 4))
        else:
            # Rightmost opposing post: Red No-Entry X LED (red[4..5])
            cv.set(px + 1, 19, C("red", 5))
            cv.set(px + 4, 19, C("red", 4))
            cv.rect(px + 2, 20, px + 3, 21, C("red", 5))
            cv.set(px + 1, 22, C("red", 4))
            cv.set(px + 4, 22, C("red", 4))

        # Recessed Dark Stainless Plinth & Rounded Bullnose Base (y=27..29)
        cv.hline(px, px + 5, 27, C("steel", 1))
        cv.set(px + 1, 27, C("steel", 3))
        cv.hline(px + 1, px + 4, 28, C("kuro", 1))
        cv.set(px + 1, 28, C("steel", 2))
        # Yellow tactile floor safety stud accent in front of pedestal
        cv.hline(px + 2, px + 3, 29, C("kuro", 2))

    return cv


# ==============================================================================
# 6. mc-ogv2-subway-kiosk-map.png (48x32, 3x2 tiles, hang)
#    Illuminated Metro Line Map & Arrival Board (지하철 노선도 라이트박스 & 행선안내기)
# ==============================================================================
def build_subway_kiosk_map() -> Canvas:
    cv = Canvas(48, 32)

    # --- Overhead Ceiling Suspension Struts (hang mount, y=0..4) ---
    for sx in (7, 23, 39):
        max_y = 3 if sx < 30 else 4
        for y in range(0, max_y + 1):
            cv.set(sx, y, C("steel", 5))
            cv.set(sx + 1, y, C("steel", 1))
        cv.hline(sx - 1, sx + 2, max_y, C("kuro", 2))

    # ==========================================================================
    # Left 2 Tiles (x=1..31, y=3..29): Backlit Seoul Metro Network Map Lightbox
    # ==========================================================================
    # 3/4 Top Metallic Bevel (y=3..4)
    cv.hline(3, 29, 3, C("steel", 2))
    cv.hline(2, 30, 4, C("steel", 5))
    cv.hline(3, 20, 4, C("cw", 5))

    # Rounded Anodized Aluminum Frame (x=1..31, y=5..29)
    cv.rrect(1, 5, 31, 29, C("kuro", 1), cut=1)
    cv.vline(1, 6, 28, C("kuro", 3))
    cv.vline(31, 6, 28, C("kuro", 0))
    cv.hline(2, 30, 29, C("kuro", 0))
    cv.hline(2, 30, 28, C("steel", 3))  # brushed bottom aluminum lip

    # Seoul Metro Navy Header Strip (x=3..29, y=6..8)
    cv.rect(3, 6, 29, 8, C("navy", 1))
    cv.hline(3, 29, 6, C("navy", 2))
    # Green/White Line-2 Station Roundel + Title Pixels + Transfer Badges
    cv.rect(4, 6, 6, 8, C("foliage", 5))
    cv.set(5, 7, C("cw", 6))
    for tx in (8, 9, 11, 12, 14, 15, 17):
        cv.set(tx, 7, C("cw", 6 if tx < 14 else 5))
    cv.set(24, 7, C("blue", 4))
    cv.set(26, 7, C("orange", 4))
    cv.set(28, 7, C("teal", 4))

    # Illuminated Backlit Map Canvas (x=3..29, y=9..27)
    cv.rect(3, 9, 29, 27, C("cw", 6))
    # Soft inner lightbox edge glow
    cv.hline(3, 29, 9, C("cw", 4))
    cv.hline(3, 29, 27, C("cw", 4))
    cv.vline(3, 9, 27, C("cw", 5))
    cv.vline(29, 9, 27, C("cw", 4))

    # Sinuous Han River (한강) cutting across the city (glass[5..6])
    river_pts = [
        (3, 20), (4, 20), (5, 20), (6, 19), (7, 19), (8, 19), (9, 19),
        (10, 20), (11, 20), (12, 21), (13, 21), (14, 21), (15, 21),
        (16, 20), (17, 20), (18, 20), (19, 19), (20, 19), (21, 19),
        (22, 20), (23, 20), (24, 20), (25, 21), (26, 21), (27, 20),
        (28, 20), (29, 20),
    ]
    for rx, ry in river_pts:
        cv.set(rx, ry, C("glass", 5))
        if ry + 1 <= 26:
            cv.set(rx, ry + 1, C("glass", 6))

    # Multi-Line Intersecting Subway Network:
    # 1) Line 1 Dark Blue (SW -> NE trunk)
    cv.line(5, 26, 14, 17, C("blue", 4))
    cv.line(14, 17, 25, 10, C("blue", 4))

    # 2) Line 3 Orange (NW -> SE diagonal)
    cv.line(6, 10, 15, 15, C("orange", 4))
    cv.line(15, 15, 23, 26, C("orange", 4))

    # 3) Line 4 Teal/Cyan (NE -> SW diagonal)
    cv.line(21, 10, 15, 17, C("teal", 4))
    cv.line(15, 17, 9, 26, C("teal", 4))

    # 4) Line 5 Pink/Magenta (West -> East cross-town)
    cv.line(4, 15, 15, 16, C("pink", 4))
    cv.line(15, 16, 28, 15, C("pink", 4))

    # 5) Iconic Line 2 Green Circular Ring Loop (foliage[4..5], x=8..23, y=11..23)
    cv.hline(10, 21, 11, C("foliage", 4))
    cv.hline(10, 21, 23, C("foliage", 4))
    cv.vline(8, 13, 21, C("foliage", 4))
    cv.vline(23, 13, 21, C("foliage", 4))
    cv.set(9, 12, C("foliage", 5))
    cv.set(22, 12, C("foliage", 4))
    cv.set(9, 22, C("foliage", 4))
    cv.set(22, 22, C("foliage", 4))

    # Crisp Transfer Station Nodes & Red "You Are Here" Pin
    transfers = [(8, 15), (12, 11), (19, 11), (23, 15), (11, 23), (20, 23), (15, 15)]
    for sx, sy in transfers:
        cv.set(sx, sy, C("cw", 6))
        if sx + 1 < 29:
            cv.set(sx + 1, sy, C("navy", 2))
    # Prominent red "현위치" You-Are-Here marker at central hub
    cv.set(15, 16, C("red", 5))
    cv.set(16, 16, C("red", 4))

    # Mini Map Legend Box in Bottom-Right of Canvas (x=25..28, y=23..26)
    cv.rect(25, 23, 28, 26, C("cw", 4))
    cv.set(26, 24, C("foliage", 4))
    cv.set(27, 24, C("blue", 4))
    cv.set(26, 25, C("orange", 4))
    cv.set(27, 25, C("pink", 4))

    # --- Structural Conduit Arm Connecting Left Map & Right Arrival Board ---
    cv.rect(31, 11, 32, 13, C("steel", 3))
    cv.hline(31, 32, 11, C("steel", 5))
    cv.rect(31, 19, 32, 21, C("steel", 2))

    # ==========================================================================
    # Right 1 Tile (x=32..46, y=5..25): Dark LED Train-Arrival Board ("이번열차 진입")
    # ==========================================================================
    # Stepped height (y=5..25 vs y=3..29) creates an authentic non-boxy station silhouette!
    cv.hline(33, 45, 5, C("steel", 5))
    cv.hline(34, 41, 5, C("cw", 5))
    cv.rrect(32, 6, 46, 25, C("kuro", 1), cut=1)
    cv.vline(32, 7, 24, C("kuro", 3))
    cv.vline(46, 7, 24, C("kuro", 0))
    cv.hline(33, 45, 25, C("kuro", 0))

    # Upper Directional Sign Header (x=33..45, y=7..9)
    cv.rect(33, 7, 45, 9, C("navy", 1))
    cv.rect(34, 7, 35, 8, C("foliage", 5))  # Line 2 badge
    cv.hline(37, 41, 8, C("cw", 5))         # destination station label
    cv.rect(43, 7, 44, 8, C("yellow", 4))   # Exit badge!

    # Recessed Pitch-Dark LED Matrix Screen (x=33..45, y=10..23 — kuro[0] #14121f, 0 pure black!)
    cv.rect(33, 10, 45, 23, C("kuro", 0))
    cv.hline(33, 45, 10, C("ink", 0))
    cv.hline(33, 45, 15, C("kuro", 1))      # LED matrix row separator

    # Row 1 (y=11..14): Glowing Hangul LED Glyphs "이번열차" (yellow/amber) + "진입" (red/orange)
    # "이번열차" compact 4-block LED characters (x=34..40, y=11..13)
    cv.vline(34, 11, 13, C("yellow", 5))     # 이
    cv.set(35, 12, C("yellow", 4))
    cv.rect(36, 11, 36, 13, C("yellow", 5))  # 번
    cv.set(37, 11, C("yellow", 4))
    cv.set(37, 13, C("yellow", 5))
    cv.vline(39, 11, 13, C("yellow", 5))     # 열차
    cv.set(40, 12, C("orange", 4))
    cv.set(40, 13, C("yellow", 4))

    # "진입" glowing red/orange alert characters (x=42..44, y=11..14)
    cv.hline(42, 43, 11, C("red", 5))
    cv.set(42, 12, C("orange", 5))
    cv.set(43, 13, C("red", 4))
    cv.vline(44, 11, 13, C("red", 5))
    cv.set(42, 14, C("red", 4))
    cv.set(44, 14, C("orange", 4))

    # Row 2 (y=16..22): Live Subway Track Line & Approaching Train LED Graphic!
    # Track bar & station stops (y=21..22)
    cv.hline(34, 44, 21, C("kuro", 3))
    cv.set(35, 21, C("foliage", 5))  # current station (blinking green)
    cv.set(35, 22, C("cw", 5))
    cv.set(39, 21, C("cw", 5))       # prev station 1
    cv.set(43, 21, C("cw", 4))       # prev station 2

    # Blinking approaching arrow chevron (x=36..37, y=18..19)
    cv.set(36, 18, C("orange", 5))
    cv.set(37, 17, C("red", 4))
    cv.set(37, 19, C("red", 4))

    # Approaching Mini Metro Train Car Icon (x=39..44, y=17..20)
    cv.rect(39, 17, 44, 19, C("foliage", 5))
    cv.hline(40, 44, 17, C("cw", 6))         # roof highlight
    cv.set(39, 18, C("glass", 6))            # front cab windshield
    cv.set(39, 19, C("yellow", 5))           # bright headlight!
    cv.set(41, 18, C("glass", 5))            # side window
    cv.set(43, 18, C("glass", 5))            # side window
    cv.hline(40, 43, 20, C("kuro", 4))       # bogie wheels

    return cv


def main() -> int:
    builders = [
        ("mc-ogv2-hosp-bed-iv.png", build_hosp_bed_iv),
        ("mc-ogv2-hosp-exam-desk.png", build_hosp_exam_desk),
        ("mc-ogv2-pharm-counter.png", build_pharm_counter),
        ("mc-ogv2-hosp-ct-scanner.png", build_hosp_ct_scanner),
        ("mc-ogv2-subway-gates.png", build_subway_gates),
        ("mc-ogv2-subway-kiosk-map.png", build_subway_kiosk_map),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_ok = True
    print(f"{'Sprite':<30} {'Dim':<8} {'Opaque':>7} {'Colors':>7} {'PV':>4} {'AV':>4} {'Black':>6} {'Status'}")
    print("-" * 82)
    for filename, fn in builders:
        cv = fn()
        out_path = OUT_DIR / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, ALLOWED_RGB, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        if not rep.ok:
            all_ok = False
        print(
            f"{filename:<30} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6} {status}"
        )

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
