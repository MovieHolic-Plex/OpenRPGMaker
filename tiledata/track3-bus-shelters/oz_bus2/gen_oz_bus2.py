#!/usr/bin/env python3
"""Generate 64x48 (4x3 tiles) 3/4 top-down Quarantine-Zone Weathered Night Bus Shelter.

Output files (in the same scratch directory):
  - oz-bus2-shelter.png (64x48 RGBA, binary alpha, locked occult-zombie palette)
  - preview_4x.png (256x192 nearest-neighbor on dark asphalt ground)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

BUILDING_GEN_ROOT = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab/harness/building-gen"
)
sys.path.insert(0, str(BUILDING_GEN_ROOT))

from building_gen.palette import load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = BUILDING_GEN_ROOT / "palettes" / "occult-zombie.json"
OUT_DIR = Path(__file__).resolve().parent
OUT_PNG = OUT_DIR / "oz-bus2-shelter.png"
PREVIEW_PNG = OUT_DIR / "preview_4x.png"

W, H = 64, 48


class PixelCanvas:
    def __init__(self, width: int, height: int, ramps: dict[str, tuple[tuple[int, int, int], ...]]) -> None:
        self.w = width
        self.h = height
        self.ramps = ramps
        self.buf = np.zeros((height, width, 4), dtype=np.uint8)

    def c(self, ramp: str, idx: int) -> tuple[int, int, int]:
        if ramp not in self.ramps:
            raise ValueError(f"Unknown palette ramp: {ramp}")
        cols = self.ramps[ramp]
        if idx < 0 or idx >= len(cols):
            raise ValueError(f"Ramp {ramp} index {idx} out of range 0..{len(cols) - 1}")
        return cols[idx]

    def px(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            r, g, b = self.c(ramp, idx)
            self.buf[y, x] = (r, g, b, 255)

    def clear_px(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, ramp: str, idx: int) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, ramp, idx)

    def vline(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, ramp, idx)

    def rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.px(x, y, ramp, idx)

    def line(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, ramp, idx)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


def draw_grounded_shadow_and_pad(cv: PixelCanvas) -> None:
    """Grounded contact shadow (y=43..46) and weathered concrete shelter curb pad."""
    # Outer soft contact shadow on asphalt (y=43..46)
    cv.hline(3, 49, 46, "asphalt", 1)
    cv.hline(2, 50, 45, "asphalt", 1)
    cv.hline(1, 50, 44, "pavement", 0)
    cv.hline(1, 50, 43, "ink", 1)
    # Taper rounded corners of main contact shadow
    cv.clear_px(3, 46)
    cv.clear_px(49, 46)
    cv.px(4, 46, "pavement", 0)
    cv.px(48, 46, "pavement", 0)
    cv.hline(4, 47, 45, "ink", 1)

    # Right sign pole contact shadow (x=52..60, y=43..46), elongated slightly right due to pole tilt
    cv.hline(53, 59, 46, "asphalt", 1)
    cv.hline(52, 60, 45, "pavement", 0)
    cv.hline(52, 60, 44, "ink", 1)
    cv.hline(53, 59, 43, "ink", 1)
    cv.px(54, 45, "ink", 1)
    cv.px(55, 45, "ink", 1)
    cv.px(56, 45, "ink", 1)
    cv.px(57, 45, "ink", 1)

    # Concrete bus-stop base pad / curb under shelter (x=5..48, y=39..43)
    cv.rect(6, 39, 47, 42, "pavement", 2)
    cv.hline(6, 47, 39, "pavement", 1)
    cv.hline(6, 47, 42, "pavement", 3)
    cv.hline(5, 48, 43, "pavement", 1)
    # Curb slab expansion joints & cracks
    for jx in (17, 29, 40):
        cv.vline(jx, 40, 42, "pavement", 1)
        cv.px(jx + 1, 41, "pavement", 3)
    cv.px(23, 41, "asphalt", 1)
    cv.px(24, 42, "asphalt", 1)
    cv.px(33, 40, "pavement", 1)

    # Deep shadow cast directly underneath the steel waiting bench (x=14..40, y=38..41)
    cv.rect(14, 39, 40, 41, "asphalt", 1)
    cv.hline(15, 39, 40, "ink", 1)

    # Tiny glinting shattered glass shards on the concrete pad
    cv.px(25, 41, "glass", 5)
    cv.px(28, 42, "glass", 4)
    cv.px(31, 41, "glass", 6)
    cv.px(22, 42, "glass", 4)


def draw_back_frame_and_cracked_glass(cv: PixelCanvas) -> None:
    """3/4 side glass returns, structural steel frame, cracked night glass, tape & talismans."""
    # Rear-left 3/4 depth return panel (x=5..8, y=16..42)
    cv.vline(5, 16, 41, "ink", 1)
    cv.vline(6, 16, 41, "steel", 1)
    cv.vline(7, 17, 39, "glass", 1)
    # Subtle side glass reflection & crack on 3/4 return
    cv.vline(7, 21, 26, "glass", 2)
    cv.px(7, 23, "glass", 4)
    cv.px(7, 24, "glass", 3)
    cv.px(6, 40, "steel", 2)
    cv.px(7, 40, "steel", 2)
    cv.px(7, 41, "steel", 1)

    # Front-left main structural steel pillar (x=8..9, y=16..43)
    cv.vline(8, 16, 43, "steel", 2)
    cv.vline(9, 16, 43, "steel", 3)
    cv.vline(8, 18, 26, "steel", 3)
    cv.vline(9, 20, 32, "steel", 4)
    # Rust & scuffing at pillar base
    cv.px(8, 41, "cha", 2)
    cv.px(9, 42, "cha", 3)
    cv.rect(7, 42, 10, 43, "steel", 1)
    cv.px(8, 42, "steel", 3)

    # Right 3/4 structural steel pillar & side return (x=45..48, y=16..43)
    cv.vline(45, 17, 42, "steel", 1)
    cv.vline(46, 16, 43, "steel", 3)
    cv.vline(47, 16, 43, "steel", 2)
    cv.vline(48, 16, 42, "ink", 1)
    cv.vline(46, 20, 30, "steel", 4)
    cv.px(47, 39, "cha", 2)
    cv.px(46, 41, "cha", 3)
    cv.rect(45, 42, 48, 43, "steel", 1)
    cv.px(46, 42, "steel", 3)

    # Back wall upper header rail (y=17..19) & lower kickplate sill (y=37..39)
    cv.rect(10, 17, 44, 19, "steel", 1)
    cv.hline(10, 44, 19, "steel", 2)
    cv.rect(10, 37, 44, 39, "steel", 1)
    cv.hline(10, 44, 37, "steel", 3)
    cv.hline(10, 44, 38, "steel", 2)
    # Rust spots along bottom kickplate
    for rx in (12, 19, 28, 36, 42):
        cv.px(rx, 38, "cha", 2)

    # Three dark night glass bays:
    # Bay 1: x=10..19, Bay 2: x=22..32, Bay 3: x=35..44 (y=20..36)
    bays = [(10, 19), (22, 32), (35, 44)]
    for bx0, bx1 in bays:
        cv.rect(bx0, 20, bx1, 36, "glass", 1)
        cv.hline(bx0, bx1, 20, "glass", 0)
        # Clean, intentional diagonal night-glass sheen band (no noisy modulo dots)
        cv.line(bx0 + 1, 24, bx0 + 5, 20, "glass", 2)
        cv.line(bx0 + 2, 24, bx0 + 6, 20, "glass", 2)
        cv.line(bx0 + 1, 33, bx1 - 1, 25, "glass", 2)

    # Intermediate steel mullions (x=20..21 and x=33..34, y=19..38)
    for mx in (20, 33):
        cv.vline(mx, 19, 38, "steel", 3)
        cv.vline(mx + 1, 19, 38, "steel", 1)
        cv.px(mx, 19, "cha", 4)  # warm light catch from tube above

    # Warm amber bounce light on upper transom & top glass edge (x=15..31, y=19..20)
    cv.hline(16, 30, 19, "cha", 3)
    cv.hline(19, 26, 19, "cha", 5)
    for wx in (17, 19, 22, 24, 29):
        cv.px(wx, 20, "cha", 3)

    # --- Bay 2 Heavy Spiderweb Cracks & Shattered Void (x=22..32, y=20..26) ---
    # Positioned clearly in upper-middle Bay 2 so it stands out above the bench backrest
    shatter_void = [
        (26, 22), (27, 22),
        (25, 23), (26, 23), (27, 23), (28, 23),
        (26, 24), (27, 24),
    ]
    for sx, sy in shatter_void:
        cv.px(sx, sy, "asphalt", 0)
    fracture_rim = [
        (25, 22, 6), (28, 22, 5), (24, 23, 6), (29, 23, 6),
        (25, 24, 5), (28, 24, 5), (26, 21, 5), (27, 21, 6),
    ]
    for fx, fy, fidx in fracture_rim:
        cv.px(fx, fy, "glass", fidx)
    # Radiating spiderweb fracture rays
    cv.line(25, 22, 22, 20, "glass", 5)
    cv.line(28, 22, 32, 20, "glass", 5)
    cv.px(30, 21, "glass", 6)
    cv.line(29, 23, 32, 25, "glass", 4)
    cv.line(25, 24, 22, 26, "glass", 4)

    # Secondary fracture cracks in Bay 1 and Bay 3
    cv.line(10, 21, 13, 24, "glass", 4)
    cv.px(11, 22, "glass", 5)
    cv.line(41, 30, 44, 35, "glass", 4)
    cv.px(42, 32, "glass", 5)

    # --- Official Faded Quarantine Notice Poster in Bay 3 (x=36..41, y=21..26) ---
    cv.rect(36, 21, 41, 26, "cream", 4)
    cv.hline(36, 41, 21, "red", 2)
    cv.px(37, 21, "red", 3)
    cv.px(40, 21, "red", 3)
    cv.hline(37, 40, 23, "steel", 2)
    cv.hline(37, 39, 25, "steel", 2)
    cv.px(40, 25, "red", 2)  # red quarantine seal

    # --- Yellow Quarantine Warning Tape Strips Plastered Across Glass ---
    # Strip A: Bay 1 lower-left to center (visible left of bench! x=10..24, y=31->24)
    for tx in range(10, 25):
        ty = 31 - ((tx - 10) * 7) // 14
        if tx % 3 == 0:
            cv.px(tx, ty, "ibushi", 1)
        else:
            cv.px(tx, ty, "yellow", 5 if tx < 19 else 4)
        if tx < 15:
            cv.px(tx, ty + 1, "yellow", 3 if tx % 3 != 1 else 2)

    # Strip B: Long diagonal hazard tape across Bay 2 crack -> Bay 3 right edge (x=23..44, y=24->31)
    for tx in range(23, 45):
        ty = 24 + ((tx - 23) * 7) // 21
        if (tx + 1) % 3 == 0:
            cv.px(tx, ty, "ibushi", 1)
        else:
            cv.px(tx, ty, "yellow", 4)
        if tx >= 39:
            cv.px(tx, ty + 1, "yellow", 3 if (tx % 3 != 0) else 2)

    # Torn dangling tail of warning tape in Bay 3 (x=43, y=32..35)
    cv.px(43, 32, "yellow", 4)
    cv.px(43, 33, "ibushi", 1)
    cv.px(42, 34, "yellow", 4)
    cv.px(42, 35, "yellow", 3)

    # --- Eerie Korean Paper Talismans (부적) Pasted Over Glass & Pillar ---
    # Talisman 1: Bay 1 upper-middle (x=14..16, y=21..25)
    cv.rect(14, 21, 16, 25, "yellow", 4)
    cv.px(14, 21, "yellow", 5)
    cv.px(15, 21, "aka", 4)
    cv.px(15, 22, "red", 2)
    cv.px(14, 23, "red", 3)
    cv.px(16, 23, "red", 2)
    cv.px(15, 24, "red", 2)

    # Talisman 2: Bay 2 sealing left side of shatter crack (x=22..24, y=21..25)
    cv.rect(22, 21, 24, 25, "orange", 5)
    cv.px(22, 21, "yellow", 5)
    cv.px(23, 22, "red", 2)
    cv.px(23, 23, "aka", 3)
    cv.px(22, 24, "red", 3)
    cv.px(24, 24, "red", 2)

    # Talisman 3: Bay 3 upper-right beside notice poster (x=42..43, y=22..25)
    cv.rect(42, 22, 43, 25, "yellow", 4)
    cv.px(42, 23, "red", 2)
    cv.px(43, 24, "red", 3)

    # Talisman 4: Pasted onto front-left steel pillar (x=8..9, y=24..27)
    cv.rect(8, 24, 9, 27, "yellow", 4)
    cv.px(8, 25, "red", 2)
    cv.px(9, 26, "red", 3)


def draw_fluorescent_tube(cv: PixelCanvas) -> None:
    """Flickering dim amber fluorescent tube mounted underneath the canopy (y=17..18)."""
    # Metal ballast housing under soffit (x=13..41, y=17)
    cv.hline(13, 41, 17, "steel", 2)
    cv.px(13, 17, "steel", 3)
    cv.px(14, 17, "steel", 4)
    cv.px(40, 17, "steel", 4)
    cv.px(41, 17, "steel", 3)

    # Fluorescent glass tube (x=15..39, y=18)
    # Left-center glowing flickering warm amber, right end sputtered dim/dead
    cv.hline(15, 17, 18, "cha", 5)
    cv.hline(18, 25, 18, "cha", 7)   # brightest amber-gold flicker core
    cv.px(20, 18, "yellow", 5)       # hot filament hotspot
    cv.px(21, 18, "yellow", 5)
    cv.hline(26, 29, 18, "cha", 6)
    cv.hline(30, 32, 18, "cha", 4)
    # Flickering gap & dying amber spark on right half of tube
    cv.hline(33, 38, 18, "yellow", 2)
    cv.px(35, 18, "cha", 3)
    cv.px(37, 18, "cha", 6)          # isolated sputter spark at right cathode
    cv.px(39, 18, "cha", 4)

    # Warm amber glow spill onto ballast bar directly above (y=17)
    cv.hline(18, 26, 17, "cha", 5)
    cv.hline(15, 17, 17, "cha", 3)
    cv.hline(27, 30, 17, "cha", 3)


def draw_canopy(cv: PixelCanvas) -> None:
    """Weathered dark navy/slate flat 3/4 metal canopy (y=3..16, x=3..50)."""
    # 3/4 orthographic perspective: rear edge x=5..48 at y=3, widening to x=3..50 at y=6..16
    for y in range(3, 14):
        if y == 3:
            x0, x1 = 5, 48
        elif y in (4, 5):
            x0, x1 = 4, 49
        else:
            x0, x1 = 3, 50

        for x in range(x0, x1 + 1):
            if y == 3:
                cv.px(x, y, "kawara", 0)
            elif x == x0 or x == x1:
                cv.px(x, y, "ink", 1)
            elif y == 4:
                # Crisp moonlight top-rear coping rim
                cv.px(x, y, "tile", 4 if x < 36 else 3)
            elif y == 13:
                # Front metallic drip-lip highlight before vertical fascia
                cv.px(x, y, "tile", 4 if x < 38 else 3)
            else:
                # Clean planar 3/4 sheet-metal roof gradient (no noisy diagonal dithering)
                if y in (5, 6):
                    cv.px(x, y, "tile", 2)
                elif y in (7, 8, 9):
                    cv.px(x, y, "kawara", 2)
                else:
                    cv.px(x, y, "tile", 1)

    # Subtle specular sheet-metal patches & weathered scuff variation across the 4 roof bays
    cv.hline(6, 13, 5, "tile", 3)
    cv.hline(17, 24, 5, "tile", 3)
    cv.hline(28, 34, 5, "tile", 3)
    cv.hline(18, 23, 6, "kawara", 3)
    cv.hline(40, 46, 6, "kawara", 2)
    cv.hline(17, 22, 9, "tile", 1)
    cv.hline(40, 47, 10, "kawara", 1)

    # Left & right inner roof curb trim bevels
    cv.vline(4, 6, 12, "tile", 3)
    cv.vline(49, 6, 12, "kawara", 1)

    # Standing-seam structural metal ribs across 3/4 roof deck (4 bays)
    for seam_x in (15, 26, 37):
        for sy in range(4, 13):
            cv.px(seam_x, sy, "tile", 4 if sy < 9 else 3)
            cv.px(seam_x + 1, sy, "kawara", 1)

    # Weathered grime pools, rust streaks & quarantine neglect on roof surface
    cv.rect(28, 8, 34, 11, "kawara", 1)
    cv.hline(29, 33, 10, "rooftile", 1)
    rust_pts = [
        (14, 11, 2), (14, 12, 3), (15, 12, 3), (16, 12, 2),
        (25, 12, 2), (26, 11, 2), (27, 12, 3),
        (38, 10, 2), (38, 11, 3), (39, 12, 3), (40, 12, 2),
        (45, 12, 2), (46, 11, 2), (8, 12, 2),
    ]
    for rx, ry, ridx in rust_pts:
        cv.px(rx, ry, "cha", ridx)
    cv.px(15, 13, "cha", 3)
    cv.px(26, 13, "rooftile", 3)
    cv.px(39, 13, "cha", 3)

    # Small rooftop emergency solar/telemetry unit on left bay (x=8..13, y=6..9)
    cv.rect(8, 6, 13, 9, "steel", 1)
    cv.hline(8, 13, 6, "steel", 4)
    cv.rect(9, 7, 12, 8, "glass", 2)
    cv.px(9, 7, "glass", 4)
    cv.px(12, 8, "red", 2)  # dim red status LED

    # Front vertical metal fascia / valance (x=3..50, y=14..16) — razor-sharp horizontal beam
    cv.hline(3, 50, 14, "navy", 2)
    cv.hline(3, 50, 15, "navy", 1)
    cv.hline(3, 50, 16, "ink", 1)
    cv.vline(3, 13, 16, "ink", 1)
    cv.vline(50, 13, 16, "ink", 1)
    cv.px(4, 14, "navy", 3)
    cv.px(4, 15, "navy", 2)

    # Faded Korean municipal bus transit badge on left fascia (x=6..13, y=14..15)
    cv.hline(6, 9, 14, "teal", 3)
    cv.hline(6, 9, 15, "teal", 2)
    cv.hline(10, 13, 14, "coolwhite", 4)
    cv.hline(10, 13, 15, "coolwhite", 2)
    cv.px(11, 14, "navy", 2)

    # Peeling quarantine hazard decal on right fascia (x=40..45, y=14..15)
    for hx in range(40, 46):
        if hx % 2 == 0:
            cv.px(hx, 14, "yellow", 4)
            cv.px(hx, 15, "ibushi", 1)
        else:
            cv.px(hx, 14, "ibushi", 1)
            cv.px(hx, 15, "yellow", 3)

    # Subtle warm amber catch-light ONLY along the bottom soffit lip (y=16) right above the tube
    cv.hline(18, 27, 16, "cha", 3)
    cv.hline(20, 24, 16, "cha", 4)


def draw_waiting_bench(cv: PixelCanvas) -> None:
    """Scuffed steel waiting bench (body y=26..35, grounded legs y=36..41)."""
    # Support pedestals anchored to shelter pad (y=36..41)
    for lx in (16, 26, 36):
        cv.vline(lx, 36, 41, "steel", 2)
        cv.vline(lx + 1, 36, 41, "steel", 1)
        cv.px(lx - 1, 41, "steel", 2)
        cv.px(lx + 2, 41, "steel", 1)

    # Slatted stainless-steel backrest (x=14..39, y=26..29)
    cv.hline(14, 39, 26, "steel", 4)
    # Warm amber sheen on backrest top rail under the flickering tube
    cv.hline(18, 26, 26, "yellow", 4)
    cv.hline(20, 24, 26, "cha", 6)

    cv.hline(14, 39, 27, "steel", 1)  # shadow slot between upper & mid slat
    cv.hline(14, 39, 28, "steel", 3)  # mid horizontal steel slat
    cv.hline(31, 39, 28, "steel", 2)  # dimmer right side
    cv.hline(14, 39, 29, "steel", 1)  # lower backrest recess
    # Vertical backrest frame uprights aligned with 4-seat dividers
    for vx in (14, 20, 27, 34, 39):
        cv.vline(vx, 26, 29, "steel", 3 if vx < 34 else 2)
    # Rust/blood smudge & scuffs on backrest
    cv.px(23, 28, "cha", 3)
    cv.px(32, 27, "red", 1)
    cv.px(33, 28, "cha", 2)

    # 3/4 Horizontal steel seat deck (x=13..40, y=30..33)
    cv.rect(13, 30, 40, 32, "steel", 3)
    cv.hline(13, 40, 30, "steel", 2)
    # Contoured 4-seat sheen & warm amber reflection on left-center seats
    cv.rect(15, 31, 19, 32, "steel", 4)
    cv.rect(21, 31, 26, 32, "steel", 4)
    cv.px(21, 31, "yellow", 3)
    cv.px(22, 31, "yellow", 3)
    cv.rect(35, 31, 39, 32, "steel", 2)
    cv.px(37, 32, "cha", 2)

    # Curved steel anti-sleep seat dividers / armrests
    for ax in (13, 20, 27, 34, 40):
        cv.px(ax, 29, "steel", 4)
        cv.px(ax, 30, "steel", 5)
        cv.px(ax, 31, "steel", 4)
        cv.px(ax, 32, "steel", 2)

    # Forgotten crumpled yellow talisman/flyer scrap on seat 3 (x=29..30, y=31..32)
    cv.px(29, 31, "yellow", 4)
    cv.px(30, 31, "yellow", 5)
    cv.px(29, 32, "red", 2)

    # Front bullnose seat lip & under-apron (x=13..40, y=33..35)
    cv.hline(13, 40, 33, "steel", 5)
    for sx in (16, 24, 25, 35, 38):
        cv.px(sx, 33, "steel", 3)
    cv.px(25, 33, "cha", 3)
    cv.hline(13, 40, 34, "steel", 2)
    cv.hline(13, 40, 35, "ink", 1)
    cv.px(13, 34, "ink", 1)
    cv.px(40, 34, "ink", 1)


def draw_left_sandbags_and_trash(cv: PixelCanvas) -> None:
    """Stacked quarantine sandbags and street trash at left base (x=1..13, y=35..44)."""
    def sandbag(x0: int, y0: int, w: int, h: int, tone_shift: int = 0) -> None:
        # Draw plump woven burlap sandbag with dark seam & highlights
        for dy in range(h):
            for dx in range(w):
                # Rounded corners
                if (dx == 0 or dx == w - 1) and (dy == 0 or dy == h - 1):
                    continue
                gx, gy = x0 + dx, y0 + dy
                if dy == 0:
                    cv.px(gx, gy, "straw", min(4, 3 + tone_shift))
                elif dy == h - 1 or dx == w - 1:
                    cv.px(gx, gy, "straw", 0)
                elif dx == 0:
                    cv.px(gx, gy, "straw", 1)
                elif dy == 1:
                    cv.px(gx, gy, "straw", min(4, 2 + tone_shift))
                else:
                    cv.px(gx, gy, "earth", 1 if (dx + dy) % 2 == 0 else 0)
        # Cinched tie-neck on left or right end
        cv.px(x0 + 1, y0 + h // 2, "straw", 4)
        cv.px(x0 + w - 2, y0 + h // 2, "straw", 1)

    # Bottom-left sandbag (x=1..7, y=39..43)
    sandbag(1, 39, 7, 5, tone_shift=0)
    # Bottom-right sandbag overlapping pillar foot (x=5..11, y=40..44)
    sandbag(5, 40, 7, 5, tone_shift=1)
    # Upper stacked sandbag (x=2..8, y=36..39)
    sandbag(2, 36, 7, 4, tone_shift=1)

    # Slumped dark blue plastic trash bag next to sandbags (x=10..13, y=40..44)
    cv.rect(10, 41, 12, 43, "navy", 2)
    cv.px(11, 39, "navy", 3)  # tied bag ears
    cv.px(10, 40, "navy", 2)
    cv.px(11, 40, "blue", 3)
    cv.px(12, 40, "navy", 1)
    cv.px(10, 41, "blue", 3)  # plastic specular crinkle
    cv.px(11, 42, "blue", 2)
    cv.px(13, 42, "navy", 1)
    cv.hline(10, 13, 44, "ink", 1)

    # Crushed red/orange can & paper litter scrap at (x=13..14, y=43..44)
    cv.px(13, 43, "aka", 4)
    cv.px(14, 43, "kinari", 4)
    cv.px(14, 44, "aka", 2)


def draw_tilted_bus_sign_pole(cv: PixelCanvas) -> None:
    """Tilted bus-stop sign pole on the right (strictly within x=52..60, y=6..44)."""
    # Cracked concrete cylindrical bollard base (x=52..58, y=40..44)
    cv.hline(53, 57, 40, "concrete", 4)
    cv.rect(52, 41, 58, 43, "concrete", 2)
    cv.vline(52, 41, 43, "concrete", 1)
    cv.vline(53, 41, 43, "concrete", 3)
    cv.vline(58, 41, 43, "ink", 1)
    cv.hline(53, 57, 44, "ink", 1)
    # Rusted metal pole collar at top of base
    cv.px(54, 40, "cha", 3)
    cv.px(55, 40, "cha", 2)

    # Continuous tilted steel pole leaning rightwards from bottom (x=55, y=39) up to sign head (x=58, y=14)
    for py in range(14, 40):
        if py >= 33:
            px_x = 55
        elif py >= 26:
            px_x = 56
        elif py >= 19:
            px_x = 57
        else:
            px_x = 58
        cv.px(px_x, py, "steel", 4)
        cv.px(min(60, px_x + 1), py, "steel", 1)

    # Side-mounted Korean route timetable flag hanging off the left of the tilted pole (x=52..56, y=18..26)
    cv.rect(52, 18, 56, 26, "ink", 1)
    cv.rect(53, 19, 55, 25, "kinari", 3)
    # Mounting brackets connecting timetable flag to tilted pole at x=57
    cv.px(56, 19, "steel", 3)
    cv.px(56, 24, "steel", 3)
    # Teal/blue municipal route header strip
    cv.hline(53, 55, 19, "teal", 3)
    # Schedule grid dots & rust spot
    cv.px(53, 21, "steel", 2)
    cv.px(55, 21, "steel", 2)
    cv.px(53, 23, "steel", 2)
    cv.px(55, 23, "cha", 3)
    # Diagonal strip of yellow quarantine tape stuck across timetable bottom
    cv.px(53, 24, "yellow", 4)
    cv.px(54, 25, "yellow", 4)
    cv.px(55, 25, "yellow", 3)

    # Tilted circular Korean municipal bus-stop sign disc atop pole (x=53..60, y=6..14)
    for dy in range(9):
        for dx in range(8):
            if (dx in (0, 7) and dy in (0, 1, 7, 8)) or (dx in (1, 6) and dy in (0, 8)):
                continue
            gx, gy = 53 + dx, 6 + dy
            is_edge = (
                dy in (0, 8)
                or dx in (0, 7)
                or (dx in (1, 6) and dy in (1, 7))
            )
            if is_edge:
                if dy == 8 or dx == 7:
                    cv.px(gx, gy, "ink", 1)
                elif dy <= 2 and dx <= 4:
                    cv.px(gx, gy, "blue", 4)
                else:
                    cv.px(gx, gy, "blue", 2)
            else:
                cv.px(gx, gy, "coolwhite", 4)

    # Mini pixel bus pictogram inside sign face (x=55..58, y=8..12)
    cv.rect(55, 8, 58, 11, "blue", 2)
    cv.hline(55, 58, 9, "glass", 5)  # bus windshield
    cv.px(55, 11, "yellow", 5)       # left headlight
    cv.px(58, 11, "yellow", 5)       # right headlight
    cv.px(55, 12, "ink", 1)          # left tire
    cv.px(58, 12, "ink", 1)          # right tire

    # Red quarantine slash / blood-rust streak across the tilted sign face
    cv.line(54, 12, 59, 8, "red", 2)
    cv.px(56, 10, "red", 3)
    cv.px(57, 9, "red", 3)


def build_preview_4x(sprite: Image.Image, ramps: dict[str, tuple[tuple[int, int, int], ...]]) -> Image.Image:
    """Render 256x192 (4x nearest-neighbor) preview on dark asphalt ground."""
    bg = np.zeros((H, W, 4), dtype=np.uint8)
    asphalt = ramps["asphalt"]
    lane = ramps["lane"]
    pavement = ramps["pavement"]

    for y in range(H):
        for x in range(W):
            # Subtle night sidewalk curb line at y=42 and dark asphalt road texture
            if y < 38:
                c = asphalt[1] if (x * 7 + y * 13) % 17 != 0 else asphalt[2]
            elif y == 38:
                c = pavement[1]
            else:
                c = asphalt[0] if (x * 5 + y * 11) % 9 != 0 else asphalt[1]
            bg[y, x] = (c[0], c[1], c[2], 255)

    # Faint weathered dashed bus-bay road marking near bottom right/left
    for lx in range(4, 22):
        bg[47, lx] = (*lane[0], 255)
    for lx in range(34, 52):
        bg[47, lx] = (*lane[0], 255)

    base = Image.fromarray(bg, mode="RGBA")
    comp = Image.alpha_composite(base, sprite)
    return comp.resize((W * 4, H * 4), resample=Image.Resampling.NEAREST)


def main() -> None:
    pal = load_palette(PALETTE_PATH)
    cv = PixelCanvas(W, H, pal.ramps)

    draw_grounded_shadow_and_pad(cv)
    draw_back_frame_and_cracked_glass(cv)
    draw_fluorescent_tube(cv)
    draw_canopy(cv)
    draw_waiting_bench(cv)
    draw_left_sandbags_and_trash(cv)
    draw_tilted_bus_sign_pole(cv)

    sprite = cv.to_image()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sprite.save(OUT_PNG)

    report = verify_part_image(OUT_PNG, pal)
    if not report.ok:
        raise ValueError(f"verify_part_image failed: {report.errors}")
    if report.palette_violations != 0:
        raise ValueError(f"Expected pv=0, got {report.palette_violations}")
    if report.alpha_violations != 0:
        raise ValueError(f"Expected av=0, got {report.alpha_violations}")
    if report.pure_black_pixels != 0:
        raise ValueError(f"Expected pure_black=0, got {report.pure_black_pixels}")
    if (report.width, report.height) != (64, 48):
        raise ValueError(f"Expected 64x48, got {report.width}x{report.height}")

    preview = build_preview_4x(sprite, pal.ramps)
    preview.save(PREVIEW_PNG)

    sha = pixel_sha256(sprite)
    print(
        f"PASS: {OUT_PNG.name} ({report.width}x{report.height}) | "
        f"opaque={report.opaque_pixels} | colors={report.unique_colors} | "
        f"pv={report.palette_violations} | av={report.alpha_violations} | "
        f"pure_black={report.pure_black_pixels} | "
        f"interior_dark0_ratio={report.interior_dark0_ratio:.4f} | "
        f"sha256={sha}"
    )


if __name__ == "__main__":
    main()
