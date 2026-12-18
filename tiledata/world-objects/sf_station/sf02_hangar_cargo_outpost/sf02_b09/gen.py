#!/usr/bin/env python3
"""1-Pass Blank-Slate 3/4 pixel-art generator for SF02 batch sf02_b09.

Slug: sf02_hangar_cargo_outpost / Batch: sf02_b09
Title: 사이버네틱스·클리닉·가상현실 아케이드 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked RGBA, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (25-45% top plane + front elevation, top-left daylight,
             soft bottom-right contact shadow; Class C floor decal flat on deck)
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

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb: RGBA = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to hunter-gate RGBA palette tuples."""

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

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def chamfer_fill(self, x0: int, y0: int, x1: int, y1: int, ch: int, col: RGBA) -> None:
        """Filled octagon / chamfered box to prevent boxy rectangular silhouettes."""
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, ch - min(dy_top, dy_bot))
            if x0 + inset <= x1 - inset:
                self.hline(x0 + inset, x1 - inset, y, col)

    def chamfer_outline(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ch: int,
        fill_col: RGBA,
        out_col: RGBA,
    ) -> None:
        self.chamfer_fill(x0, y0, x1, y1, ch, out_col)
        if x1 - x0 >= 2 and y1 - y0 >= 2:
            self.chamfer_fill(x0 + 1, y0 + 1, x1 - 1, y1 - 1, max(0, ch - 1), fill_col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def ring(self, cx: float, cy: float, rx: float, ry: float, r_in_x: float, r_in_y: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx_o = (x - cx) / max(rx, 0.1)
                dy_o = (y - cy) / max(ry, 0.1)
                dx_i = (x - cx) / max(r_in_x, 0.1)
                dy_i = (y - cy) / max(r_in_y, 0.1)
                if dx_o * dx_o + dy_o * dy_o <= 1.0 and dx_i * dx_i + dy_i * dy_i >= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA, ch: int = 2) -> None:
        """Draw chamfered ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, ch - min(dy_top, dy_bot))
            for x in range(x0 + inset, x1 - inset + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if self.buf[y, x, 3] == 0:
                    dx = (x - cx) / max(rx, 0.1)
                    dy = (y - cy) / max(ry, 0.1)
                    if dx * dx + dy * dy <= 1.0:
                        self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w02-cyb-chair (2x3 = 32x48, Class A)
# Articulated metallic neuro-link surgery chair crowned with optical headset visor.
# ---------------------------------------------------------------------------
def make_cyb_chair() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    nav = R["navy"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    ora = R["orange"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.shadow_ellipse(17.0, 43.0, 11.5, 3.8, asp[0])
    c.shadow_ellipse(18.0, 44.0, 10.5, 2.8, asp[1])

    # Coiled umbilical power cable curving out right side (x=24..28, y=28..41)
    for cx, cy, cc in [
        (24, 39, kur[1]), (25, 40, kur[1]), (26, 40, kur[2]), (27, 39, kur[1]),
        (28, 38, kur[2]), (28, 37, gls[5]), (27, 36, kur[2]), (26, 35, kur[1]),
        (26, 34, tea[4]), (25, 33, kur[2]),
    ]:
        c.px(cx, cy, cc)

    # Bolted octagonal surgical floor base (y=36..44, x=6..25)
    c.chamfer_outline(6, 36, 25, 44, 3, stl[2], stl[0])
    c.chamfer_fill(7, 37, 24, 41, 2, stl[3])
    c.hline(9, 19, 37, stl[5])  # top-left sunlit rim
    c.hline(9, 22, 43, stl[1])
    for bx, by in [(9, 39), (22, 39), (9, 42), (22, 42)]:
        c.px(bx, by, stl[5])
    # Central hydraulic column (x=13..18, y=32..39)
    c.rect(13, 33, 18, 39, stl[1])
    c.rect(14, 33, 17, 38, stl[4])
    c.vline(14, 33, 38, stl[6])

    # Overhead neuro-link gantry crown & dorsal spine (y=2..16, x=7..24)
    c.chamfer_outline(8, 2, 23, 9, 3, cwh[3], cwh[0])
    c.chamfer_fill(9, 3, 22, 7, 2, cwh[4])
    c.hline(11, 18, 3, whi[6])  # crisp top-left daylight highlight on crown top plane
    c.hline(10, 21, 4, cwh[5])
    c.px(15, 5, ora[4])  # neural-sync armed amber LED
    c.px(16, 5, gls[6])

    # Lateral optical micro-probe arms (x=6..9 and x=22..25, y=8..14)
    c.rect(6, 9, 8, 14, stl[0])
    c.vline(7, 9, 13, stl[4])
    c.px(7, 10, whi[5])
    c.px(8, 13, gls[6])  # left temple laser emitter
    c.rect(23, 9, 25, 14, stl[0])
    c.vline(24, 9, 13, stl[3])
    c.px(23, 13, gls[6])  # right temple laser emitter

    # Suspended wraparound optical headset visor (x=9..22, y=8..14)
    c.chamfer_outline(9, 8, 22, 14, 2, kur[1], gls[0])
    c.rect(10, 9, 21, 10, stl[4])  # visor brow bar
    c.hline(11, 17, 9, whi[5])
    # Luminous cyan wraparound visor optics (y=11..13, x=10..21)
    c.rect(10, 11, 21, 13, gls[4])
    c.hline(11, 20, 11, gls[5])
    c.hline(11, 15, 11, whi[6])  # specular visor gleam
    c.hline(11, 20, 12, tea[5])
    c.px(13, 12, gls[6])
    c.px(18, 12, gls[6])

    # Reclined exo-shell backrest & padded shoulder wings (y=14..28, x=7..24)
    c.chamfer_outline(7, 14, 24, 28, 2, cwh[2], cwh[0])
    # Sunlit top shoulder bevels (3/4 top plane of chair shoulders y=15..18)
    c.rect(8, 15, 10, 26, cwh[4])
    c.vline(8, 15, 22, whi[5])
    c.rect(21, 15, 23, 26, cwh[3])
    c.hline(8, 10, 15, whi[6])
    c.hline(21, 23, 15, cwh[4])

    # Ribbed dark-navy bio-leather backrest cushion (x=10..21, y=15..27)
    c.rect(10, 15, 21, 27, nav[1])
    # Cervical neck bolster (y=15..17)
    c.rect(12, 15, 19, 17, nav[3])
    c.hline(12, 17, 15, til[4])
    # 3 segmented backrest ribs
    for ry in (19, 22, 25):
        c.hline(11, 20, ry, nav[3])
        c.hline(11, 17, ry, til[4])
        c.hline(11, 20, ry + 1, nav[2])
    # Spine cyan telemetry piping down center of cushion
    c.vline(15, 18, 26, gls[4])
    c.vline(16, 18, 26, tea[4])

    # Articulated cyber-armrests (left x=3..8, right x=23..28, y=21..33)
    # Left armrest with wrist restraint clamp
    c.chamfer_outline(3, 21, 8, 32, 1, stl[2], stl[0])
    c.rect(4, 22, 7, 27, cwh[4])  # flat 3/4 armrest top plane
    c.vline(4, 22, 26, whi[5])
    c.rect(4, 24, 7, 26, nav[3])  # forearm pad
    c.hline(4, 7, 25, stl[5])  # chrome wrist cuff
    c.rect(4, 28, 7, 31, stl[2])
    # Right armrest with glowing cyan holo-biometric pad
    c.chamfer_outline(23, 21, 28, 32, 1, stl[2], stl[0])
    c.rect(24, 22, 27, 27, cwh[3])  # flat 3/4 armrest top plane
    c.rect(24, 23, 27, 26, gls[1])  # mini holo-pad bezel
    c.rect(25, 24, 26, 25, gls[6])  # glowing cyan readout
    c.px(24, 24, tea[5])
    c.rect(24, 28, 27, 31, stl[1])

    # Ergonomic 3/4 horizontal seat cushion top plane (x=8..23, y=27..34 -> 8px deep flat seat!)
    c.chamfer_outline(8, 27, 23, 35, 2, nav[2], nav[0])
    c.rect(9, 28, 22, 33, nav[3])
    c.rect(9, 28, 14, 32, til[4])  # left thigh bolster catching top-left sun
    c.rect(17, 28, 21, 32, til[3])  # right thigh bolster
    c.vline(15, 28, 33, nav[1])  # center seat contour groove
    c.vline(16, 28, 33, nav[1])
    c.hline(10, 21, 33, gls[5])  # cyan neon edge piping on seat front lip

    # Articulated split leg-rest & twin chrome foot stirrups (y=34..43, x=8..23)
    # Center actuator spine
    c.rect(15, 34, 16, 41, stl[3])
    # Left calf support & foot stirrup (x=9..14)
    c.rect(9, 34, 14, 40, nav[0])
    c.rect(10, 35, 13, 39, nav[3])
    c.vline(10, 35, 38, til[4])
    c.rect(9, 41, 14, 43, stl[0])
    c.hline(10, 13, 41, stl[5])
    c.hline(10, 13, 42, whi[5])
    # Right calf support & foot stirrup (x=17..22)
    c.rect(17, 34, 22, 40, nav[0])
    c.rect(18, 35, 21, 39, nav[2])
    c.vline(18, 35, 38, nav[3])
    c.rect(17, 41, 22, 43, stl[0])
    c.hline(18, 21, 41, stl[4])
    c.hline(18, 21, 42, stl[5])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w02-cyb-limb (3x3 = 48x48, Class A)
# Backlit glass clinic showcase displaying sleek titanium prosthetic arms and optics.
# ---------------------------------------------------------------------------
def make_cyb_limb() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    ora = R["orange"]
    kur = R["kuro"]
    til = R["tile"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.shadow_under(5, 46, 42, 46, asp[0], ch=3)
    c.shadow_under(6, 45, 43, 45, asp[1], ch=2)

    # Main beveled octagonal showcase body (x=3..44, y=2..44, 3px corner chamfers)
    c.chamfer_outline(3, 2, 44, 44, 3, stl[2], stl[0])

    # Top 3/4 canopy hood (y=2..14 -> 13px deep = 29% top plane!)
    c.chamfer_outline(3, 2, 44, 14, 3, cwh[4], cwh[0])
    c.chamfer_fill(5, 3, 42, 12, 2, cwh[5])
    c.hline(7, 39, 3, whi[6])  # top-left crown bevel
    c.hline(5, 42, 12, whi[6])  # crisp front canopy lip highlight
    # Recessed skylight LED diffuser panel on top plane (x=9..38, y=5..9)
    c.chamfer_outline(9, 5, 38, 9, 1, gls[5], cwh[2])
    c.hline(11, 36, 7, gls[6])
    c.hline(13, 30, 6, whi[6])
    # Top panel seam lines
    c.vline(18, 3, 12, cwh[3])
    c.vline(29, 3, 12, cwh[3])

    # Front header brow fascia (y=13..15, x=4..43)
    c.rect(4, 13, 43, 15, stl[2])
    c.hline(4, 43, 13, stl[4])
    c.hline(4, 43, 15, stl[0])
    # Clinic medical-cybernetics cross badge at center (x=22..25, y=13..15)
    c.rect(22, 13, 25, 15, tea[4])
    c.hline(22, 25, 14, gls[6])
    c.vline(23, 13, 15, whi[6])
    # Bay header indicator LEDs
    for lx, lc in [(10, gls[6]), (12, tea[5]), (35, gls[6]), (37, ora[4])]:
        c.px(lx, 14, lc)

    # Backlit glass display chamber (y=16..35, x=4..43)
    c.rect(4, 16, 43, 35, gls[0])
    # 3 backlit clinic vitrine bays: Bay1 (6..16), Bay2 (19..28), Bay3 (31..41)
    bays = [(6, 16), (19, 28), (31, 41)]
    for bx0, bx1 in bays:
        c.rect(bx0, 16, bx1, 34, gls[2])
        c.rect(bx0, 17, bx1, 23, gls[3])
        c.hline(bx0, bx1, 16, gls[5])  # top LED wash bar
        c.hline(bx0 + 1, bx1 - 1, 17, gls[6])
        # Vitrine floor display stage (y=32..34)
        c.rect(bx0, 32, bx1, 34, til[1])
        c.hline(bx0, bx1, 32, til[4])

    # Vertical titanium mullions between glass bays
    for mx in (4, 17, 29, 42):
        c.rect(mx, 16, mx + 1, 35, stl[1])
        c.vline(mx, 16, 35, stl[4])

    # --- BAY 1 (x=6..16): Sleek Articulated Titanium Prosthetic Arm ---
    # Pedestal mount clamp
    c.rect(9, 31, 13, 33, stl[1])
    c.hline(10, 12, 31, stl[5])
    # Forearm & elbow actuator (y=23..30, x=9..13)
    c.rect(9, 24, 13, 30, stl[1])
    c.rect(10, 24, 12, 30, cwh[5])
    c.vline(10, 24, 30, whi[6])
    c.hline(10, 12, 27, kur[1])  # articulated elbow joint ring
    c.px(11, 27, gls[6])  # glowing cyan servo core
    # Bionic palm & spread chrome fingers (y=18..23, x=8..14)
    c.rect(9, 21, 13, 23, whi[5])
    c.px(11, 22, tea[5])
    c.vline(8, 20, 22, whi[5])   # thumb
    c.vline(10, 18, 20, whi[6])  # index finger
    c.vline(11, 18, 20, cwh[4])  # middle finger
    c.vline(13, 19, 20, whi[5])  # ring/pinky

    # --- BAY 2 (x=19..28): Bionic Cyber-Leg & Hydraulic Myomer Strut ---
    # Bionic foot on pedestal (x=20..27, y=30..33)
    c.rect(20, 31, 27, 33, stl[1])
    c.hline(21, 26, 31, cwh[5])
    c.hline(20, 24, 32, whi[6])
    c.px(25, 32, tea[5])
    # Shin carbon strut + chrome piston + sapphire tendon (y=22..30)
    c.vline(21, 22, 30, kur[1])
    c.vline(22, 22, 30, stl[5])
    c.vline(23, 23, 30, whi[6])  # gleaming hydraulic rod
    c.vline(24, 23, 30, blu[4])  # glowing myomer synthetic muscle
    c.vline(25, 22, 30, kur[2])
    c.px(24, 26, gls[6])
    # Sculpted titanium knee cap housing (x=21..26, y=18..22)
    c.rect(21, 18, 26, 22, stl[1])
    c.rect(22, 19, 25, 21, cwh[5])
    c.px(22, 19, whi[6])
    c.px(24, 20, ora[4])  # amber gyro joint bearing

    # --- BAY 3 (x=31..41): Cyber-Optics Shelf & Neural Spine Implant ---
    # Upper glass shelf (y=24)
    c.hline(31, 41, 24, gls[5])
    # Left optic implant (x=32..35, y=20..23): glowing cyan cyber-eye
    c.rect(32, 20, 35, 23, whi[5])
    c.px(32, 20, whi[6])
    c.rect(33, 21, 34, 22, blu[3])
    c.px(33, 21, gls[6])
    # Right optic implant (x=37..40, y=20..23): tactical amber cyber-eye
    c.rect(37, 20, 40, 23, cwh[4])
    c.rect(38, 21, 39, 22, ora[3])
    c.px(38, 21, ora[5])
    # Lower neural spinal-bridge implant (x=33..39, y=26..32)
    for sy in range(26, 32):
        sx_off = 1 if sy in (27, 28) else 0
        c.hline(34 + sx_off, 37 + sx_off, sy, stl[1])
        if sy % 2 == 0:
            c.hline(35 + sx_off, 36 + sx_off, sy, whi[6])
        else:
            c.px(35 + sx_off, sy, tea[5])
            c.px(36 + sx_off, sy, gls[6])

    # Crisp diagonal glass reflection streaks on front panes (non-occluding)
    for gx, gy in [(7, 19), (8, 18), (7, 28), (8, 27), (9, 26), (20, 18), (27, 28), (28, 27), (32, 27), (33, 26), (40, 19)]:
        c.px(gx, gy, whi[6])

    # Lower armored clinic cabinet base (y=36..44, x=3..44 chamfered)
    c.chamfer_outline(3, 36, 44, 44, 2, cwh[2], stl[0])
    c.hline(5, 42, 36, cwh[4])  # sill lip catching top-left sun
    # 3 sterile component drawers
    for bx0, bx1 in bays:
        c.rect(bx0, 37, bx1, 40, cwh[3])
        c.hline(bx0, bx1, 37, cwh[4])
        cx = (bx0 + bx1) // 2
        c.hline(cx - 2, cx + 2, 39, stl[1])  # recessed drawer handle
    # Continuous glowing cyan under-trim neon line (y=41)
    c.hline(5, 42, 41, tea[4])
    c.hline(7, 40, 41, gls[6])
    # Recessed dark kickplate (y=42..43)
    c.hline(6, 41, 42, kur[2])
    c.hline(6, 41, 43, kur[0])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w02-cyb-vrpod (2x3 = 32x48, Class A)
# Futuristic dark-and-cyan egg-shaped VR simulation booth with glowing interior screen.
# ---------------------------------------------------------------------------
def make_cyb_vrpod() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    tea = R["teal"]
    ora = R["orange"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.shadow_ellipse(17.5, 43.0, 12.5, 4.0, asp[0])
    c.shadow_ellipse(18.5, 44.0, 11.0, 3.0, asp[1])

    # Flared octagonal stabilizer base ring (y=36..45, x=4..27)
    c.chamfer_outline(4, 37, 27, 45, 4, kur[2], kur[0])
    c.chamfer_fill(6, 38, 25, 43, 3, stl[2])
    c.hline(8, 18, 38, stl[4])
    # Glowing cyan floor stabilizer arc segments
    c.hline(7, 10, 43, gls[6])
    c.hline(21, 24, 43, tea[5])
    # Front ribbed step tread (x=11..20, y=41..45)
    c.rect(11, 41, 20, 45, stl[0])
    c.rect(12, 41, 19, 44, stl[3])
    c.hline(12, 19, 41, stl[5])
    c.hline(12, 19, 43, kur[1])

    # Sculpted ovoid egg capsule body (cx=15.5, cy=21.5, rx=12.2, ry=19.2 -> y=2..40, x=3..28)
    for y in range(2, 41):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.2
            dy = (y - 21.5) / 19.2
            # Egg taper: slightly narrower toward crown (y < 21) and wider at lower belly
            taper = 1.0 - 0.08 * ((21.5 - y) / 19.2)
            d = (dx / max(taper, 0.7)) ** 2 + dy * dy
            if d <= 1.0:
                if d >= 0.84:
                    c.px(x, y, kur[0])  # dark obsidian material outline
                else:
                    # Top-left 3/4 dome & directional lighting across curved egg shell
                    light = -0.55 * dx - 0.65 * dy
                    if light > 0.48:
                        c.px(x, y, til[4])
                    elif light > 0.22:
                        c.px(x, y, kur[4])
                    elif light > -0.10:
                        c.px(x, y, kur[3])
                    elif light > -0.40:
                        c.px(x, y, kur[2])
                    else:
                        c.px(x, y, kur[1])

    # Crisp curved top-left dome specular highlight & 3/4 crown hatch seam (y=4..13)
    for hx, hy, hc in [
        (11, 5, stl[6]), (12, 5, whi[6]), (13, 5, whi[6]), (14, 5, stl[5]),
        (9, 6, stl[5]), (10, 6, whi[6]), (11, 6, whi[5]), (8, 7, stl[5]), (9, 7, stl[6]),
        (8, 8, stl[4]),
    ]:
        c.px(hx, hy, hc)
    # 3/4 top dome panel seam arc at y=11..12 + dorsal telemetry beacon
    c.hline(9, 22, 11, kur[1])
    c.rect(14, 3, 17, 4, stl[3])
    c.hline(15, 16, 4, gls[6])

    # Twin glowing cyan dorsal/cheek telemetry strips hugging outer egg curvature
    for y in range(7, 34):
        # Left & right glowing rib coordinates following ovoid curve
        dy = (y - 21.5) / 19.2
        half_w = int(round(10.2 * math.sqrt(max(0.0, 1.0 - dy * dy))))
        lx = 15 - half_w + 1
        rx = 16 + half_w - 1
        if 5 <= lx <= 9:
            c.px(lx, y, gls[6] if y < 22 else tea[4])
        if 22 <= rx <= 26:
            c.px(rx, y, tea[5] if y < 22 else tea[3])

    # Panoramic open VR cockpit bay (cx=15.5, cy=23.5, rx=7.8, ry=10.5 -> y=13..34, x=8..23)
    c.ellipse(15.5, 23.5, 8.2, 10.8, kur[0])  # weatherseal gasket
    c.ellipse(15.5, 23.5, 7.3, 9.9, nav[0])   # deep interior cavity

    # Glowing wraparound interior VR screen (upper interior y=14..24, x=9..22)
    for y in range(14, 25):
        for x in range(9, 23):
            dx = (x - 15.5) / 7.2
            dy = (y - 23.5) / 9.8
            if dx * dx + dy * dy <= 0.96:
                if y <= 16:
                    c.px(x, y, blu[3])
                elif y <= 19:
                    c.px(x, y, gls[4])
                elif y == 20:
                    c.px(x, y, whi[6] if 12 <= x <= 19 else gls[6])  # glowing VR horizon line!
                else:
                    c.px(x, y, blu[4] if (x + y) % 2 == 0 else gls[5])  # holo perspective grid
    # Wireframe mountain/star glyphs on curved VR screen
    for sx, sy, sc in [
        (12, 16, gls[6]), (15, 18, whi[6]), (14, 19, gls[6]), (16, 19, gls[6]),
        (19, 17, tea[5]), (11, 18, tea[5]),
    ]:
        c.px(sx, sy, sc)

    # Interior reclined VR dive seat & cheek bolsters (y=24..33, x=10..21)
    c.rect(13, 22, 18, 25, nav[3])  # inner headrest
    c.hline(14, 17, 22, til[4])
    c.rect(11, 25, 20, 32, nav[2])  # contoured seat back & cushion
    c.hline(12, 19, 27, nav[3])
    c.hline(12, 18, 30, til[3])
    # Side acoustic/neural bolsters inside pod
    c.vline(10, 23, 30, stl[3])
    c.vline(21, 23, 30, stl[2])
    c.px(10, 26, gls[6])
    c.px(21, 26, gls[6])

    # Lower front armored breastplate & dive-lock status bar (y=33..38, x=9..22)
    c.chamfer_outline(9, 33, 22, 38, 2, stl[3], kur[0])
    c.hline(11, 20, 34, stl[5])
    c.hline(12, 17, 36, gls[6])  # active dive telemetry bar
    c.px(19, 36, ora[5])         # biometric lock amber indicator

    return c


# ---------------------------------------------------------------------------
# 4. sf-w02-cyb-arcade (2x3 = 32x48, Class A)
# Sleek futuristic standing game cabinet projecting bright cyan pixel graphics.
# ---------------------------------------------------------------------------
def make_cyb_arcade() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    nav = R["navy"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    ora = R["orange"]
    pnk = R["pink"]
    red = R["red"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.shadow_under(7, 28, 42, 46, asp[0], ch=2)
    c.shadow_under(8, 27, 43, 45, asp[1], ch=1)

    # Top 3/4 marquee hood (x=5..26, y=3..12 -> overhanging angled arcade crown)
    c.chamfer_outline(5, 3, 26, 12, 2, stl[3], kur[0])
    # Visible 3/4 top roof plane (y=4..8)
    c.rect(7, 4, 24, 8, til[4])
    c.hline(7, 22, 4, cwh[5])  # sunlit top-left crown edge
    c.hline(7, 24, 5, til[5])
    # Holo-projector vent bar on roof
    c.rect(10, 6, 21, 7, kur[1])
    c.hline(11, 20, 6, gls[5])

    # Backlit neon arcade marquee sign (y=9..12, x=6..25)
    c.rect(6, 9, 25, 12, nav[0])
    c.rect(7, 10, 24, 11, nav[2])
    # Pixel-art neon marquee title glyphs (cyan + pink + amber)
    for mx, my, mc in [
        (8, 10, gls[6]), (9, 10, gls[6]), (8, 11, tea[5]),
        (11, 10, gls[6]), (11, 11, gls[6]), (12, 11, tea[5]),
        (14, 10, pnk[5]), (15, 10, pnk[4]), (14, 11, pnk[4]),
        (17, 10, ora[5]), (18, 10, ora[4]), (18, 11, ora[5]),
        (20, 10, gls[6]), (21, 11, gls[6]), (23, 10, whi[6]), (23, 11, tea[5]),
    ]:
        c.px(mx, my, mc)

    # Recessed holo-screen chamber & side wing fins (y=13..25, x=5..26)
    c.rect(5, 13, 26, 25, kur[0])
    # Side cabinet cheek fins with vertical cyan neon edge piping
    c.vline(5, 13, 24, kur[3])
    c.vline(6, 13, 24, gls[6])  # left neon trim
    c.vline(25, 13, 24, tea[5])  # right neon trim
    c.vline(26, 13, 24, kur[2])

    # Deep space CRT/holo game display (x=7..24, y=13..24)
    c.rect(7, 13, 24, 24, nav[0])
    for sy in range(14, 24, 2):
        c.hline(8, 23, sy, gls[0])  # subtle scanlines
    # HUD score bar at y=14
    c.hline(8, 12, 14, ora[5])
    c.hline(19, 23, 14, gls[5])
    # Bright cyan pixel graphics: enemy invaders at top, laser shots, player starfighter!
    for gx, gy, gc in [
        # Enemy pixel sprites
        (10, 16, pnk[4]), (11, 16, pnk[5]), (12, 16, pnk[4]), (10, 17, pnk[3]), (12, 17, pnk[3]),
        (19, 16, tea[5]), (20, 16, gls[6]), (21, 16, tea[5]), (19, 17, tea[4]), (21, 17, tea[4]),
        (15, 15, ora[5]), (16, 15, whi[6]),
        # Twin upward laser bolts
        (14, 18, ora[5]), (14, 19, gls[6]),
        (17, 17, ora[5]), (17, 18, gls[6]),
        # Player cyan pixel starfighter (x=13..18, y=21..23)
        (15, 20, whi[6]), (16, 20, whi[6]),
        (14, 21, gls[6]), (15, 21, whi[6]), (16, 21, gls[6]), (17, 21, gls[6]),
        (13, 22, tea[5]), (14, 22, gls[5]), (15, 22, ora[5]), (16, 22, ora[5]), (17, 22, gls[5]), (18, 22, tea[5]),
    ]:
        c.px(gx, gy, gc)
    # Upward holo-emitter lens strip at screen base (y=24)
    c.hline(9, 22, 24, gls[4])
    c.px(12, 24, gls[6])
    c.px(19, 24, gls[6])

    # Jutting 3/4 2-player control deck (x=3..28, y=25..31 -> projects 2px wider!)
    c.chamfer_outline(3, 25, 28, 31, 2, cwh[3], stl[0])
    c.rect(5, 25, 26, 29, cwh[4])  # flat 3/4 control panel top surface
    c.hline(5, 26, 25, whi[5])
    # Front neon bullnose edge (y=30)
    c.hline(5, 26, 30, gls[6])
    # Player 1 joystick & arcade buttons (left)
    c.vline(8, 26, 28, kur[1])
    c.px(8, 25, red[4])
    c.px(7, 25, pnk[5])  # balltop highlight
    c.px(11, 27, gls[6])
    c.px(13, 26, tea[5])
    c.px(13, 28, ora[5])
    # Player 2 joystick & arcade buttons (right)
    c.vline(19, 26, 28, kur[1])
    c.px(19, 25, gls[6])
    c.px(18, 25, whi[6])
    c.px(22, 27, pnk[4])
    c.px(24, 26, gls[5])
    c.px(24, 28, ora[5])

    # Tapered lower cabinet pedestal (x=6..25, y=32..44)
    c.rect(6, 32, 25, 44, kur[0])
    c.rect(7, 32, 24, 43, til[2])
    c.vline(7, 32, 43, til[4])  # left lit edge
    c.vline(8, 33, 42, gls[5])  # side cyan piping continuation
    c.vline(23, 33, 42, tea[4])
    # Recessed dark service door & glowing credit-chip acceptor (x=10..21, y=33..42)
    c.rect(10, 33, 21, 42, kur[2])
    c.frame(10, 33, 21, 42, kur[1])
    # Credit/coin slot module
    c.rect(14, 35, 17, 39, stl[1])
    c.px(15, 36, ora[5])
    c.px(15, 37, ora[4])
    c.px(16, 36, gls[6])
    # Flared chrome leveling feet
    c.rect(6, 43, 9, 44, stl[4])
    c.rect(22, 43, 25, 44, stl[3])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w02-cyb-sim (3x2 = 48x32, Class A)
# Compact hydraulic-mounted cockpit simulator pod with wraparound cyan visor.
# ---------------------------------------------------------------------------
def make_cyb_sim() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    ora = R["orange"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.shadow_under(7, 45, 27, 30, asp[0], ch=3)
    c.shadow_under(8, 44, 28, 29, asp[1], ch=2)

    # Heavy octagonal steel 3-axis motion platform base on deck (x=7..41, y=23..29)
    c.chamfer_outline(7, 23, 41, 29, 3, stl[2], stl[0])
    c.chamfer_fill(9, 24, 39, 27, 2, stl[3])
    c.hline(10, 34, 24, stl[5])  # sunlit top deck edge
    # Hazard amber-and-dark chevron stripes along front curb (y=28)
    for hx in range(11, 38):
        c.px(hx, 28, ora[4] if (hx // 2) % 2 == 0 else kur[1])
    # Bolted floor anchor pads
    for bx in (9, 39):
        c.px(bx, 26, whi[5])

    # Three 3-axis hydraulic actuator pistons supporting pod (rear-left, center, front-right)
    # Rear-left angled piston (x=11..15, y=18..25)
    c.line(12, 25, 14, 19, kur[1])
    c.line(13, 25, 15, 19, stl[5])
    c.px(13, 22, ora[4])
    # Center-front vertical pitch piston (x=22..25, y=19..26)
    c.rect(22, 23, 25, 26, kur[1])
    c.rect(23, 19, 24, 24, whi[5])
    c.hline(22, 25, 23, ora[4])
    # Front-right angled piston (x=32..36, y=18..25)
    c.line(35, 25, 33, 19, kur[1])
    c.line(34, 25, 32, 19, stl[5])
    c.px(34, 22, ora[4])

    # Side roll/pitch gimbal cradle yoke (x=17..27, y=15..22)
    c.chamfer_outline(18, 16, 26, 21, 2, stl[3], stl[0])
    c.hline(19, 25, 17, stl[5])

    # Streamlined aerodynamic cockpit simulator pod (x=3..44, y=3..20, nose pointing right)
    # Sculpted tapered hull silhouette via per-row profile
    row_spans = {
        3: (13, 29),
        4: (10, 33),
        5: (7, 36),
        6: (5, 38),
        7: (4, 40),
        8: (3, 41),
        9: (3, 42),
        10: (3, 43),
        11: (3, 44),
        12: (3, 44),
        13: (4, 44),
        14: (4, 43),
        15: (5, 42),
        16: (7, 40),
        17: (9, 37),
        18: (12, 33),
        19: (16, 29),
    }
    for y, (x0, x1) in row_spans.items():
        c.hline(x0, x1, y, stl[0])
        if x1 - x0 >= 2:
            if y <= 8:
                col = cwh[5]  # sunlit 3/4 upper fuselage roof plane (35% height!)
            elif y <= 12:
                col = cwh[4]
            elif y <= 15:
                col = cwh[3]
            else:
                col = stl[3]  # shaded lower belly
            c.hline(x0 + 1, x1 - 1, y, col)
    # Restore top/bottom crisp outline boundary where width steps sharply
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            if y - 1 not in row_spans or not (row_spans[y - 1][0] <= x <= row_spans[y - 1][1]):
                c.px(x, y, cwh[0] if y <= 10 else stl[0])
            if y + 1 not in row_spans or not (row_spans[y + 1][0] <= x <= row_spans[y + 1][1]):
                c.px(x, y, stl[0])

    # Crisp dorsal top-left highlight & cobalt racing stripe on upper hull
    c.hline(12, 28, 4, whi[6])
    c.hline(9, 25, 5, whi[6])
    c.hline(10, 22, 11, blu[4])
    c.hline(10, 23, 12, blu[3])

    # Rear cooling vents & glowing fusion telemetry port on tail (x=4..10, y=7..14)
    c.rect(5, 8, 9, 13, kur[1])
    for vy in (9, 11, 13):
        c.hline(6, 8, vy, stl[4])
    c.vline(4, 9, 12, gls[6])  # glowing cyan aft thruster simulator light

    # Wraparound luminous cyan cockpit visor canopy (x=23..41, y=6..15)
    visor_spans = {
        6: (26, 35),
        7: (24, 38),
        8: (23, 39),
        9: (23, 40),
        10: (23, 41),
        11: (24, 41),
        12: (25, 41),
        13: (27, 40),
        14: (30, 38),
    }
    for y, (vx0, vx1) in visor_spans.items():
        c.hline(vx0, vx1, y, gls[0])
        if vx1 - vx0 >= 2:
            fill = gls[5] if y <= 9 else (gls[4] if y <= 11 else blu[3])
            c.hline(vx0 + 1, vx1 - 1, y, fill)
    # Canopy specular highlight & internal glowing HUD reticle
    c.hline(27, 34, 7, whi[6])
    c.hline(25, 31, 8, gls[6])
    c.px(34, 10, tea[5])
    c.px(35, 10, ora[5])  # glowing HUD target pip inside visor
    c.px(36, 10, tea[5])

    # Side gimbal pivot hub & stub winglet on mid-fuselage (x=15..24, y=13..18)
    c.chamfer_outline(14, 13, 24, 18, 2, stl[4], stl[0])
    c.hline(16, 22, 14, whi[5])
    c.rect(19, 15, 21, 17, kur[1])
    c.px(20, 16, gls[6])  # central gimbal axis LED
    c.px(15, 16, ora[5])  # port winglet beacon

    return c


# ---------------------------------------------------------------------------
# 6. sf-w02-cyb-repair (3x2 = 48x32, Class A)
# Tech workbench with illuminated magnifier lens, micro-servos, and glowing chip trays.
# ---------------------------------------------------------------------------
def make_cyb_repair() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    ora = R["orange"]
    red = R["red"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow under left/right pedestals & open knee-well
    c.shadow_under(4, 18, 28, 30, asp[0], ch=1)
    c.shadow_under(30, 46, 28, 30, asp[0], ch=1)
    c.shadow_under(17, 31, 26, 29, asp[0], ch=1)

    # Rear stepped tool riser & benchtop oscilloscope (y=2..9, x=6..42)
    # Center micro-driver & solder spool rack (x=18..29, y=4..9)
    c.rect(18, 4, 29, 9, stl[0])
    c.rect(19, 5, 28, 8, stl[3])
    c.hline(19, 28, 5, stl[5])
    for tx, tc in [(20, red[4]), (22, ora[5]), (24, tea[5]), (26, gls[6]), (27, ora[4])]:
        c.vline(tx, 3, 6, tc)

    # Right digital oscilloscope unit (x=31..42, y=2..9)
    c.chamfer_outline(31, 2, 42, 9, 1, cwh[3], stl[0])
    c.hline(32, 41, 3, whi[5])  # 3/4 top bezel of scope
    c.rect(32, 4, 38, 8, kur[0])  # CRT/OLED scope screen
    # Glowing green/cyan waveform trace
    for wx, wy, wc in [(33, 6, grn[4]), (34, 5, grn[5]), (35, 7, grn[5]), (36, 5, gls[6]), (37, 6, grn[4])]:
        c.px(wx, wy, wc)
    c.px(40, 5, stl[5])  # rotary dial
    c.px(40, 7, ora[4])

    # Wide 3/4 workbench tabletop (x=2..45, y=8..18 -> 11px deep = 38% top plane!)
    c.chamfer_outline(2, 8, 45, 18, 2, stl[4], stl[0])
    c.hline(4, 43, 9, stl[5])
    c.hline(4, 43, 17, cwh[5])  # crisp front lip highlight

    # Recessed dark-teal ESD anti-static work mat (x=6..29, y=9..16)
    c.rect(6, 9, 29, 16, tea[0])
    c.rect(7, 10, 28, 15, tea[1])
    c.hline(7, 28, 10, tea[2])

    # Disassembled bionic hand / micro-servo assembly on ESD mat (x=14..23, y=11..15)
    c.rect(15, 12, 21, 14, whi[5])
    c.hline(16, 20, 11, whi[6])
    c.px(14, 12, stl[5])
    c.px(14, 14, stl[5])
    c.px(18, 13, gls[6])  # exposed glowing neuro-core
    c.px(20, 13, ora[5])  # copper micro-coil
    c.hline(21, 23, 12, cwh[4])  # delicate finger servo linkages
    c.hline(21, 23, 14, cwh[4])

    # Precision soldering station & hot iron on right of ESD mat (x=25..28, y=10..15)
    c.rect(25, 11, 28, 14, kur[1])
    c.line(24, 14, 27, 11, stl[5])
    c.px(24, 14, ora[5])  # glowing hot soldering tip

    # Two glowing compartmentalized microchip organizer trays on right tabletop (x=31..43, y=10..16)
    for tx0 in (31, 38):
        c.rect(tx0, 10, tx0 + 5, 16, kur[1])
        c.px(tx0 + 1, 11, gls[6])
        c.px(tx0 + 3, 11, tea[5])
        c.px(tx0 + 4, 11, gls[5])
        c.px(tx0 + 1, 13, ora[5])
        c.px(tx0 + 3, 13, gls[6])
        c.px(tx0 + 2, 15, tea[5])
        c.px(tx0 + 4, 15, ora[4])

    # Articulated pantograph illuminated magnifier lamp arching from rear-left (x=6..17, y=2..12)
    c.rect(6, 6, 8, 9, stl[1])  # clamp base
    c.line(7, 6, 10, 3, whi[5])  # lower boom arm
    c.line(8, 6, 11, 3, stl[3])
    c.px(10, 3, ora[4])          # elbow tension knob
    c.line(11, 3, 14, 6, whi[5])  # upper boom arm reaching over mat
    # Circular LED ring-light magnifier lens head (cx=14.5, cy=8.5, rx=3.5, ry=2.6)
    c.ellipse(14.5, 8.5, 3.6, 2.7, stl[0])
    c.ellipse(14.5, 8.5, 2.8, 2.0, whi[6])  # bright ring-light halo
    c.ellipse(14.5, 8.5, 1.8, 1.2, gls[5])  # cyan glass magnifier center
    c.px(14, 8, whi[6])

    # Front elevation (y=19..29): Left drawer cabinet + open center knee-well + right ESD tower
    # Center recessed knee-well modesty panel & foot switch (x=17..30, y=19..27)
    c.rect(17, 19, 30, 25, kur[0])
    c.rect(18, 20, 29, 24, kur[1])
    c.hline(17, 30, 19, stl[1])  # under-desk shadow
    # Hanging power cord & soldering foot pedal
    c.vline(20, 20, 25, stl[2])
    c.rect(22, 26, 26, 28, kur[0])
    c.hline(23, 25, 26, ora[4])

    # Left 3-drawer micro-tool pedestal (x=3..16, y=19..29)
    c.rect(3, 19, 16, 29, stl[0])
    c.rect(4, 19, 15, 28, cwh[3])
    c.vline(4, 19, 28, cwh[5])
    for dy in (21, 24, 27):
        c.hline(4, 15, dy, stl[1])
        c.hline(8, 11, dy - 1, kur[1])  # drawer pull
    c.px(5, 20, red[4])
    c.px(5, 23, gls[5])

    # Right ESD power & vacuum rework tower (x=31..44, y=19..29)
    c.rect(31, 19, 44, 29, stl[0])
    c.rect(32, 19, 43, 28, stl[2])
    c.vline(32, 19, 28, stl[4])
    # Digital voltage/temp readout panel
    c.rect(34, 20, 41, 23, kur[0])
    c.hline(35, 37, 21, gls[6])
    c.hline(39, 40, 21, grn[5])
    c.px(35, 22, ora[5])
    # Lower vent grille
    for vy in (25, 27):
        c.hline(34, 41, vy, kur[1])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w02-cyb-chip (3x2 = 48x32, Class A)
# Glass-top cyber-shop retail counter displaying glowing microchips and neural cables.
# ---------------------------------------------------------------------------
def make_cyb_chip() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    nav = R["navy"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    ora = R["orange"]
    pnk = R["pink"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.shadow_under(5, 46, 27, 30, asp[0], ch=3)
    c.shadow_under(6, 45, 28, 29, asp[1], ch=2)

    # Faceted chamfered boutique counter body (x=2..45, y=6..28, 3px corner chamfers)
    c.chamfer_outline(2, 6, 45, 28, 3, kur[2], kur[0])

    # 3/4 Glass-top showcase surface (y=6..17, x=2..45 -> 12px deep = 43% top plane!)
    c.chamfer_outline(2, 6, 45, 17, 3, cwh[4], stl[0])
    c.hline(6, 41, 7, whi[6])   # sunlit rear-left chrome frame highlight
    c.hline(5, 42, 16, cwh[5])  # front chrome bullnose lip

    # Recessed illuminated velvet display vitrine inside glass top (x=15..42, y=8..15)
    c.chamfer_outline(15, 8, 42, 15, 1, nav[0], stl[2])
    c.rect(16, 9, 41, 14, gls[0])

    # Glowing neural microchip cartridges arranged on dark velvet pads (x=17..30, y=9..14)
    chips = [
        (17, 9, gls[6]), (22, 9, tea[5]), (27, 9, ora[5]),
        (17, 12, pnk[4]), (22, 12, grn[5]), (27, 12, gls[6]),
    ]
    for cx, cy, col in chips:
        c.rect(cx, cy, cx + 3, cy + 2, kur[1])  # dark wafer carrier
        c.px(cx, cy + 1, ora[4])                # gold contact pin left
        c.px(cx + 3, cy + 1, ora[4])            # gold contact pin right
        c.rect(cx + 1, cy, cx + 2, cy + 1, col) # luminous neural die core

    # Coiled silver-and-cyan neural interface jack cables on right vitrine pad (x=33..40, y=9..14)
    c.ring(36.5, 11.5, 3.3, 2.4, 1.5, 1.0, stl[5])
    c.px(35, 10, whi[6])
    c.px(38, 12, gls[6])
    c.px(39, 13, tea[5])  # glowing jack plug tip
    c.px(33, 13, ora[5])

    # Crisp diagonal glass reflection glints across counter top
    for gx, gy in [(19, 10), (20, 9), (31, 14), (32, 13), (33, 12), (40, 10)]:
        c.px(gx, gy, whi[6])

    # Raised holographic POS register & neural chip verifier on left counter (x=5..13, y=2..14)
    c.chamfer_outline(5, 8, 13, 14, 1, cwh[3], stl[0])
    c.rect(6, 9, 12, 13, cwh[5])
    c.rect(7, 11, 11, 13, tea[4])  # glowing tap-pay pad
    c.px(9, 12, gls[6])
    # Upright translucent cyan holo-POS screen (x=5..13, y=2..9)
    c.chamfer_outline(5, 2, 13, 9, 1, gls[2], stl[1])
    c.rect(6, 3, 12, 8, gls[4])
    c.hline(7, 11, 4, whi[6])
    c.hline(7, 10, 6, gls[6])
    c.px(11, 6, ora[5])

    # Front elevation (y=18..28): upper illuminated glass window + sculpted neon lower fascia
    # Upper front display glass strip (x=5..42, y=18..22)
    c.rect(5, 18, 42, 22, gls[1])
    c.hline(5, 42, 18, stl[1])  # overhang shadow under bullnose
    c.hline(6, 41, 20, gls[3])  # illuminated internal glass shelf edge
    for sx, sc in [(9, gls[6]), (18, gls[6]), (23, tea[5]), (28, ora[5]), (36, gls[5]), (14, whi[6]), (33, whi[6])]:
        c.px(sx, 19, sc)
    c.hline(5, 42, 22, stl[3])

    # Lower armored cyber-shop fascia (y=23..28) with crisp continuous cyan neon bar
    c.chamfer_fill(3, 23, 44, 27, 2, kur[2])
    # Vertical brushed steel structural ribs
    for rx in (14, 32):
        c.vline(rx, 18, 27, stl[4])
        c.vline(rx + 1, 18, 27, kur[0])
    # Vivid cyan neon accent strip (y=25)
    c.hline(5, 42, 24, tea[3])
    c.hline(5, 42, 25, gls[6])
    c.hline(6, 41, 26, tea[4])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w02-cyb-mirror (2x3 = 32x48, Class A)
# Full-length chrome smart-mirror projecting glowing blue silhouette scan lines.
# ---------------------------------------------------------------------------
def make_cyb_mirror() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    ora = R["orange"]
    pnk = R["pink"]
    grn = R["green"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.shadow_ellipse(17.5, 43.2, 13.0, 3.8, asp[0])
    c.shadow_ellipse(18.5, 44.0, 11.5, 2.8, asp[1])

    # Projecting 3/4 octagonal turntable/scanner podium on floor (x=3..28, y=36..45)
    c.chamfer_outline(3, 36, 28, 45, 4, stl[2], stl[0])
    # Visible 3/4 horizontal platform top surface (y=37..42)
    c.chamfer_fill(5, 37, 26, 42, 3, kur[2])
    c.hline(7, 24, 37, stl[4])
    # Glowing cyan holo-scanner perimeter ring on podium top
    c.hline(8, 23, 38, tea[4])
    c.hline(8, 23, 42, gls[6])
    c.vline(6, 39, 41, gls[5])
    c.vline(25, 39, 41, tea[5])
    # Twin subtle foot-stance alignment pads on turntable
    c.rect(12, 39, 14, 41, stl[3])
    c.rect(17, 39, 19, 41, stl[3])
    # Podium front elevation rim (y=43..44)
    c.hline(6, 25, 43, stl[4])
    c.hline(7, 24, 44, kur[1])

    # Sculpted chrome mirror frame & 3/4 sensor crown (x=5..26, y=3..39)
    c.chamfer_outline(5, 3, 26, 39, 2, cwh[3], stl[0])
    # Top 3/4 sensor header plane (y=3..7 -> distinct 3/4 top cap!)
    c.rect(7, 4, 24, 6, cwh[5])
    c.hline(7, 22, 4, whi[6])  # top-left daylight chrome gleam
    # Stereo 3D depth-camera brow bar (y=7..8, x=7..24)
    c.rect(7, 7, 24, 8, kur[1])
    c.px(11, 7, gls[6])  # left depth sensor lens
    c.px(15, 7, grn[5])  # center tracking lock LED
    c.px(20, 7, gls[6])  # right depth sensor lens

    # Side brushed-chrome pillars + full-height vanity LED light strips (x=5..7 & x=24..26)
    c.vline(5, 5, 38, whi[5])  # sunlit left outer chrome bevel
    c.vline(6, 9, 37, gls[6])  # left glowing LED light bar
    c.vline(25, 9, 37, gls[5]) # right glowing LED light bar
    c.vline(26, 5, 38, stl[2])

    # Full-length reflective smart-mirror glass panel (x=7..24, y=9..37)
    c.rect(7, 9, 24, 37, gls[0])
    # Subtle vertical reflective sheen gradient
    c.rect(8, 10, 23, 22, nav[1])
    c.rect(8, 23, 23, 36, gls[1])

    # Glowing blue/cyan holographic outfit-fitting silhouette inside mirror (x=11..19, y=12..35)
    # Head & neck holo-mesh (x=14..16, y=12..15)
    c.rect(14, 12, 16, 14, blu[4])
    c.hline(14, 16, 12, gls[6])
    c.px(15, 15, tea[5])
    # High-collar cyber-jacket torso & sleeves (x=11..19, y=16..24)
    c.chamfer_outline(11, 16, 19, 24, 1, blu[3], gls[5])
    c.vline(15, 16, 24, gls[6])  # glowing jacket center zip/trim
    c.vline(12, 18, 23, blu[4])
    c.vline(18, 18, 23, blu[4])
    # Fitted holo-trousers legs (x=13..17, y=25..34)
    c.rect(13, 25, 14, 34, blu[4])
    c.rect(16, 25, 17, 34, blu[3])
    c.vline(13, 25, 34, gls[5])
    c.vline(17, 25, 34, tea[5])

    # Active horizontal laser body-scan line sweeping across waist (y=22..24, x=8..23)
    c.hline(8, 23, 22, tea[4])
    c.hline(8, 23, 23, whi[6])  # intense laser scan line
    c.hline(8, 23, 24, gls[5])

    # Floating AR outfit swatch UI icons along right mirror margin (x=21..22)
    c.rect(21, 13, 22, 14, ora[5])
    c.rect(21, 17, 22, 18, pnk[4])
    c.rect(21, 27, 22, 28, gls[6])

    # Crisp diagonal mirror glass reflections
    for rx, ry in [(8, 12), (9, 11), (10, 10), (8, 31), (9, 30), (22, 34), (23, 33)]:
        c.px(rx, ry, whi[6])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w02-cyb-sofa (3x2 = 48x32, Class A)
# Modern low cyber-lounge bench accented with crisp cyan edge piping.
# ---------------------------------------------------------------------------
def make_cyb_sofa() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    nav = R["navy"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    ora = R["orange"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.shadow_under(4, 46, 26, 30, asp[0], ch=3)
    c.shadow_under(5, 45, 27, 29, asp[1], ch=2)

    # Recessed floating dark-steel plinth base with cyan underglow (x=5..42, y=23..28)
    c.chamfer_outline(5, 23, 42, 28, 2, kur[2], kur[0])
    c.hline(7, 40, 27, gls[6])  # vivid cyan floor underglow strip
    c.hline(8, 39, 26, tea[4])
    # Angled chrome corner skids
    c.rect(5, 25, 8, 27, stl[4])
    c.hline(5, 8, 25, whi[5])
    c.rect(39, 25, 42, 27, stl[3])

    # Contoured 3/4 backrest bolster top plane (x=4..43, y=4..10 -> 7px top bolster)
    c.chamfer_outline(4, 4, 43, 15, 3, nav[2], nav[0])
    # Crisp cyan neon edge piping tracing upper perimeter of backrest
    c.hline(7, 40, 5, gls[6])
    c.px(6, 6, gls[6])
    c.px(41, 6, tea[5])
    # Sunlit 3/4 top surface of backrest bolster (y=6..9)
    c.rect(7, 6, 40, 9, nav[3])
    c.hline(7, 38, 6, til[4])
    c.hline(7, 40, 9, gls[5])  # inner front crest neon piping

    # Backrest front lumbar cushions (y=10..15, x=7..40) divided into 3 seats
    c.rect(7, 10, 40, 15, nav[2])
    c.hline(7, 40, 10, nav[3])
    c.hline(7, 40, 15, nav[0])
    for sx in (18, 29):
        c.vline(sx, 6, 15, nav[0])
        c.vline(sx + 1, 6, 14, til[4])

    # Wide 3/4 horizontal seat cushion deck (x=7..40, y=15..22 -> 8px deep flat seat!)
    c.rect(7, 15, 40, 22, til[2])
    for bx0, bx1 in [(7, 17), (19, 28), (30, 40)]:
        c.rect(bx0, 16, bx1, 21, til[3])
        c.hline(bx0, bx1 - 1, 16, til[4])  # top-left sunlit cushion plane
        c.vline(bx0, 16, 20, til[4])
        # Subtle tufted dimple in each cushion center
        mx = (bx0 + bx1) // 2
        c.px(mx, 18, nav[2])
        c.px(mx + 1, 18, til[5])
    # Seat cushion dividers
    for sx in (18, 29):
        c.vline(sx, 15, 22, nav[0])

    # Continuous crisp cyan neon piping along front seat bullnose (y=22..24)
    c.hline(7, 40, 22, gls[6])
    c.hline(7, 40, 23, tea[4])
    c.hline(7, 40, 24, nav[0])

    # Sculpted wraparound cyber-armrests (left x=2..7, right x=40..45, y=9..25)
    # Left armrest with built-in glowing holo-coaster
    c.chamfer_outline(2, 9, 7, 25, 2, stl[3], stl[0])
    c.rect(3, 10, 6, 18, nav[3])   # 3/4 padded armrest top plane
    c.vline(3, 10, 18, whi[5])     # sunlit outer titanium trim
    c.vline(6, 10, 23, gls[6])     # inner cyan neon piping loop
    c.hline(4, 6, 10, gls[6])
    c.hline(3, 6, 19, gls[5])
    c.rect(4, 14, 5, 15, ora[5])   # built-in amber cup/coaster ring
    c.rect(3, 20, 6, 24, kur[2])   # front armrest elevation

    # Right armrest
    c.chamfer_outline(40, 9, 45, 25, 2, stl[2], stl[0])
    c.rect(41, 10, 44, 18, nav[2])  # 3/4 padded armrest top plane
    c.vline(41, 10, 23, gls[6])     # inner cyan neon piping loop
    c.hline(41, 43, 10, tea[5])
    c.hline(41, 44, 19, tea[5])
    c.vline(44, 11, 18, stl[4])
    c.rect(41, 20, 44, 24, kur[1])  # front armrest elevation

    return c


# ---------------------------------------------------------------------------
# 10. sf-w02-cyb-grid-dc (3x3 = 48x48, Class C, decal=True)
# Walkable luminous cyan holodeck grid floor decal (lies completely flat on deck).
# ---------------------------------------------------------------------------
def make_cyb_grid_dc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    tea = R["teal"]
    til = R["tile"]
    ora = R["orange"]
    whi = R["white"]

    # Flat flush-mounted octagonal holodeck emitter floor zone (x=2..45, y=2..45, 8px chamfers)
    # Zero drop shadow, zero vertical wall — purely flat walkable floor plate!
    c.chamfer_fill(2, 2, 45, 45, 8, stl[0])   # flush deck seam
    c.chamfer_fill(3, 3, 44, 44, 7, stl[3])   # flat brushed titanium emitter bezel
    c.chamfer_fill(4, 4, 43, 43, 6, kur[1])   # inner bezel groove
    c.chamfer_fill(5, 5, 42, 42, 5, gls[0])   # deep flat holodeck emitter glass field

    # Subtle flat micro-tile weave across interior holodeck floor
    for y in range(5, 43):
        dy_top = y - 5
        dy_bot = 42 - y
        inset = max(0, 5 - min(dy_top, dy_bot))
        for x in range(5 + inset, 42 - inset + 1):
            if (x + y) % 2 == 0:
                c.px(x, y, til[0])

    # Orthogonal luminous cyan holodeck coordinate grid lines (flat on floor)
    grid_coords = (10, 17, 23, 24, 30, 37)
    for y in range(5, 43):
        dy_top = y - 5
        dy_bot = 42 - y
        inset = max(0, 5 - min(dy_top, dy_bot))
        x_lo, x_hi = 5 + inset, 42 - inset
        for x in range(x_lo, x_hi + 1):
            on_gx = x in grid_coords
            on_gy = y in grid_coords
            is_center_x = x in (23, 24)
            is_center_y = y in (23, 24)
            if on_gx and on_gy:
                c.px(x, y, whi[6] if (is_center_x and is_center_y) else gls[6])
            elif is_center_x or is_center_y:
                c.px(x, y, tea[4])
            elif on_gx or on_gy:
                c.px(x, y, gls[3])

    # Concentric flat holodeck calibration target rings in center (cx=23.5, cy=23.5)
    c.ring(23.5, 23.5, 13.0, 13.0, 11.7, 11.7, gls[4])
    c.ring(23.5, 23.5, 7.2, 7.2, 5.9, 5.9, tea[5])
    # Center standing reticle diamond
    for rx, ry, rc in [
        (23, 23, whi[6]), (24, 23, whi[6]), (23, 24, whi[6]), (24, 24, whi[6]),
        (22, 23, gls[6]), (25, 24, gls[6]), (23, 22, gls[6]), (24, 25, gls[6]),
    ]:
        c.px(rx, ry, rc)

    # 4 cardinal flat directional holo-chevrons (N, S, W, E)
    # North chevron
    c.hline(23, 24, 8, gls[6])
    c.px(22, 7, tea[5])
    c.px(25, 7, tea[5])
    # South chevron
    c.hline(23, 24, 39, gls[6])
    c.px(22, 40, tea[5])
    c.px(25, 40, tea[5])
    # West chevron
    c.vline(8, 23, 24, gls[6])
    c.px(7, 22, tea[5])
    c.px(7, 25, tea[5])
    # East chevron
    c.vline(39, 23, 24, gls[6])
    c.px(40, 22, tea[5])
    c.px(40, 25, tea[5])

    # 8 flush corner holo-projector nodes & 4 amber diagonal safety ticks on bevels
    emitter_nodes = [
        (10, 3), (37, 3), (10, 44), (37, 44),
        (3, 10), (44, 10), (3, 37), (44, 37),
    ]
    for ex, ey in emitter_nodes:
        c.px(ex, ey, gls[6])
    for ax, ay in [(6, 6), (41, 6), (6, 41), (41, 41)]:
        c.px(ax, ay, ora[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w02-cyb-chair", 2, 3, "Class A", make_cyb_chair),
    ("sf-w02-cyb-limb", 3, 3, "Class A", make_cyb_limb),
    ("sf-w02-cyb-vrpod", 2, 3, "Class A", make_cyb_vrpod),
    ("sf-w02-cyb-arcade", 2, 3, "Class A", make_cyb_arcade),
    ("sf-w02-cyb-sim", 3, 2, "Class A", make_cyb_sim),
    ("sf-w02-cyb-repair", 3, 2, "Class A", make_cyb_repair),
    ("sf-w02-cyb-chip", 3, 2, "Class A", make_cyb_chip),
    ("sf-w02-cyb-mirror", 2, 3, "Class A", make_cyb_mirror),
    ("sf-w02-cyb-sofa", 3, 2, "Class A", make_cyb_sofa),
    ("sf-w02-cyb-grid-dc", 3, 3, "Class C", make_cyb_grid_dc),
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
        "SF02 Hangar, Cargo & Outpost - Batch sf02_b09 Cybernetics, Clinic & VR Arcade (4x QA + 1x | hunter-gate.json)",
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

        short_id = item_id.replace("sf-w02-", "")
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
