#!/usr/bin/env python3
"""1-Pass pixel-art generator for SF02 batch sf02_b02.

Slug: sf02_hangar_cargo_outpost / Batch: sf02_b02
Title: 화물 베이·컨테이너·크레인·적재 팔레트 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light; Class C flat decal)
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w02-crg-cont-bl (4x2 = 64x32, Class A)
# Corrugated reinforced blue-slate interstellar shipping container with corner locks.
# ---------------------------------------------------------------------------
def make_crg_cont_bl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    blu = R["blue"]
    til = R["tile"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    whi = R["white"]
    gls = R["glass"]
    org = R["orange"]
    asp = R["asphalt"]

    # Main hull span (x=2..59, y=3..27) + proud ISO corner castings & skid feet
    c.rect(2, 3, 59, 27, til[0])

    # 3/4 Top Roof Plane (y=3..11 -> 9px deep top plane ~35% of height)
    c.hline(7, 54, 3, til[1])          # back roof header outline
    c.hline(7, 54, 4, til[4])          # rear longitudinal steel rail
    c.rect(7, 5, 54, 9, blu[2])        # recessed blue-slate roof deck
    for rx in range(8, 53, 4):
        c.vline(rx, 5, 9, blu[4])      # sunlit left roof corrugation ridge
        c.px(rx, 5, blu[5])            # top-left glint
        c.vline(rx + 1, 5, 9, blu[3])  # rib crest
        c.vline(rx + 2, 5, 9, til[2])  # right slope
        c.vline(rx + 3, 5, 9, blu[1])  # shadow trough
    c.hline(7, 54, 10, til[5])         # front top longitudinal steel rail
    c.hline(7, 54, 11, til[6])         # crisp 1px front roof bevel highlight
    c.hline(6, 55, 12, blu[0])         # 1px under-rail shadow crease

    # Roof RFID / Orbital Transponder Puck (x=13..18, y=6..8)
    c.rect(13, 6, 18, 8, stl[2])
    c.hline(14, 17, 6, stl[5])
    c.px(15, 7, gls[6])
    c.px(16, 7, gls[4])

    # 4 Proud Top ISO Twist-Lock Corner Castings (protruding 1px up & 1px out)
    for cx0, cx1 in ((1, 6), (55, 60)):
        c.rect(cx0, 2, cx1, 11, ibu[1])
        c.rect(cx0 + 1, 3, cx1 - 1, 10, ibu[5])
        c.hline(cx0 + 1, cx1 - 1, 3, ibu[6])
        c.hline(cx0 + 1, cx1 - 1, 11, ibu[6])
        # Rear & front twist-lock oval apertures
        c.rect(cx0 + 2, 4, cx0 + 3, 5, kur[0])
        c.rect(cx0 + 2, 8, cx0 + 3, 9, kur[0])
        c.px(cx0 + 2, 5, ibu[3])
        c.px(cx0 + 2, 9, ibu[3])

    # Front Elevation Corner Columns (y=12..28)
    # Left sunlit corner post (x=1..5)
    c.rect(1, 12, 5, 28, ibu[1])
    c.rect(2, 12, 4, 24, ibu[4])
    c.vline(2, 12, 24, ibu[6])
    # Bottom-left ISO corner block
    c.rect(1, 25, 6, 29, ibu[1])
    c.rect(2, 25, 5, 28, ibu[4])
    c.hline(2, 5, 25, ibu[5])
    c.rect(3, 26, 4, 27, kur[0])

    # Right shaded corner post (x=56..60)
    c.rect(56, 12, 60, 28, ibu[0])
    c.rect(57, 12, 59, 24, ibu[3])
    c.vline(57, 12, 24, ibu[4])
    # Bottom-right ISO corner block
    c.rect(55, 25, 60, 29, ibu[0])
    c.rect(56, 25, 59, 28, ibu[3])
    c.hline(56, 59, 25, ibu[4])
    c.rect(57, 26, 58, 27, kur[0])

    # Left Main Corrugated Blue-Slate Cargo Wall (x=6..41, y=13..25)
    for x in range(6, 42):
        phase = (x - 6) % 4
        if phase == 0:
            c.vline(x, 13, 25, blu[4])
            c.vline(x, 13, 17, blu[5])
        elif phase == 1:
            c.vline(x, 13, 25, blu[3])
        elif phase == 2:
            c.vline(x, 13, 25, til[2])
        else:
            c.vline(x, 13, 25, blu[1])
            c.px(x, 25, blu[0])

    # Welded Cargo Manifest & Orbital Stencil Plate (x=9..26, y=15..21)
    c.rect(9, 15, 26, 21, til[0])
    c.rect(10, 16, 25, 20, til[1])
    c.hline(10, 25, 15, til[4])
    # Cyan star-freight chevron emblem
    c.px(12, 17, gls[6])
    c.px(13, 17, gls[5])
    c.px(11, 18, gls[5])
    c.px(12, 18, gls[6])
    c.px(12, 19, gls[4])
    # Crisp white serial stencil bars & amber hazard class block
    c.hline(15, 21, 17, whi[5])
    c.px(18, 17, til[1])
    c.hline(15, 19, 19, til[5])
    c.rect(22, 18, 24, 19, org[4])
    c.px(22, 18, org[5])

    # Center Vertical Stiffener Mullion (x=42..43, y=12..27)
    c.vline(42, 12, 27, ibu[4])
    c.vline(43, 12, 27, ibu[2])

    # Right Dual-Leaf Pressurized Access Doors (x=44..55, y=13..25)
    c.rect(44, 13, 55, 25, til[2])
    c.vline(49, 13, 25, kur[0])        # rubber center door gasket
    c.vline(50, 13, 25, til[1])
    # Recessed door panels
    c.frame(45, 14, 48, 24, blu[2])
    c.frame(51, 14, 54, 24, blu[2])
    # Twin vertical chrome locking cam-bars + cam handles
    for lx in (46, 53):
        c.vline(lx, 13, 25, stl[5])
        c.px(lx, 13, whi[5])
        c.px(lx, 18, whi[5])
        c.rect(lx, 19, lx + 1, 20, ibu[6])
        c.px(lx + 1, 20, org[4])       # orange safety latch lock

    # Lower Longitudinal Sill & Recessed Forklift Tine Pockets (y=26..28)
    c.rect(7, 26, 54, 27, til[2])
    c.hline(7, 54, 26, til[3])
    c.hline(7, 54, 28, til[0])
    # Center skid pads
    for sx0, sx1 in ((20, 25), (35, 40)):
        c.rect(sx0, 27, sx1, 29, ibu[1])
        c.hline(sx0 + 1, sx1 - 1, 28, ibu[3])
    # Twin dark recessed forklift pockets
    for fx0, fx1 in ((11, 16), (27, 32)):
        c.rect(fx0, 26, fx1, 28, kur[0])
        c.hline(fx0, fx1, 26, stl[4])
        c.hline(fx0 + 1, fx1 - 1, 28, stl[2])

    # Bottom-right soft ground contact shadow
    c.shadow_under(3, 62, 29, 30, asp[0])
    c.shadow_under(5, 61, 31, 31, asp[1])
    c.shadow_under(61, 62, 15, 28, asp[0])
    return c


# ---------------------------------------------------------------------------
# 2. sf-w02-crg-cont-or (4x2 = 64x32, Class A)
# Heavy ribbed orange-and-grey armored cargo pod marked with clean industrial stripes.
# ---------------------------------------------------------------------------
def make_crg_cont_or() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    org = R["orange"]
    mpl = R["maple"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    gls = R["glass"]
    grn = R["green"]
    red = R["red"]
    asp = R["asphalt"]

    # Chamfered octagonal armored end-caps (x=1..9 and x=53..60)
    # Left end-bell
    c.rect(3, 5, 9, 26, kur[1])
    c.rect(1, 8, 3, 23, kur[1])
    c.rect(4, 6, 9, 11, ibu[4])        # 3/4 top bevel of left bulkhead
    c.hline(4, 9, 6, ibu[5])
    c.rect(2, 9, 3, 12, ibu[4])
    c.rect(4, 12, 9, 25, kur[3])       # front face of left bulkhead
    c.rect(2, 13, 3, 22, kur[2])
    # Braided pressure manifold pipes & amber corner stud on left end-bell
    c.hline(3, 8, 15, stl[5])
    c.hline(3, 8, 16, stl[2])
    c.hline(4, 8, 20, stl[4])
    c.px(5, 9, org[5])
    c.px(5, 23, ibu[5])

    # Right end-bell
    c.rect(53, 5, 59, 26, kur[0])
    c.rect(59, 8, 61, 23, kur[0])
    c.rect(53, 6, 58, 11, ibu[3])      # 3/4 top bevel of right bulkhead
    c.rect(59, 9, 60, 12, ibu[2])
    c.rect(53, 12, 58, 25, kur[2])
    c.rect(59, 13, 60, 22, kur[1])
    c.hline(54, 59, 15, stl[4])
    c.hline(54, 59, 16, stl[1])
    c.px(57, 9, org[4])

    # Main Orange Pressurized Armored Pod Shell (x=9..53, y=3..27)
    c.rect(9, 3, 53, 27, org[0])
    # 3/4 Top Plane of Orange Hull (y=3..11 -> 9px deep)
    c.hline(9, 53, 3, mpl[1])
    c.hline(9, 53, 4, org[3])
    c.rect(9, 5, 53, 9, org[4])
    c.hline(9, 53, 6, org[5])          # top-left sunlit sheen along upper curve
    c.hline(9, 53, 10, org[5])         # crisp front bevel crest
    c.hline(9, 53, 11, org[3])
    c.hline(9, 53, 12, org[0])         # under-crest shadow line

    # Front Elevation of Orange Pod (y=13..26)
    c.rect(9, 13, 53, 17, org[3])
    c.hline(9, 53, 13, org[4])
    # Industrial diagonal hazard stripe belt (y=18..21) across orange bays
    c.hline(9, 53, 18, kur[1])
    for x in range(9, 54):
        for y in (19, 20):
            stripe = ((x + y) // 3) % 2
            c.px(x, y, org[5] if stripe == 0 else kur[1])
    c.hline(9, 53, 21, stl[3])
    # Lower armored belly (y=22..26)
    c.rect(9, 22, 53, 24, org[2])
    c.hline(9, 53, 25, org[1])
    c.hline(9, 53, 26, mpl[1])

    # Center Roof Circular Blast-Relief Valve Dome (x=29..33, y=5..9)
    c.rect(29, 5, 33, 9, kur[2])
    c.rect(30, 6, 32, 8, stl[5])
    c.px(30, 6, whi[6])
    c.px(31, 7, grn[5])

    # Bay Instruments between Exoskeletal Ribs:
    # Bay 1 (x=15..22): Armored Cryo/Pressure Telemetry Window
    c.rect(16, 14, 21, 17, kur[1])
    c.rect(17, 15, 20, 16, gls[1])
    c.px(17, 15, gls[6])
    c.px(18, 16, gls[5])
    c.px(19, 15, gls[5])
    c.px(20, 15, grn[5])

    # Bay 2 (x=28..34): Diamond Hazmat Warning Placard
    c.rect(29, 14, 33, 17, whi[6])
    c.px(29, 14, org[3])
    c.px(33, 14, org[3])
    c.px(29, 17, org[3])
    c.px(33, 17, org[3])
    c.rect(30, 15, 32, 16, red[3])
    c.px(31, 15, org[5])

    # Bay 3 (x=40..47): Heavy Magnetic Seal Handle & Lock LEDs
    c.rect(41, 14, 46, 17, kur[2])
    c.hline(42, 45, 15, stl[5])
    c.px(42, 16, grn[5])
    c.px(45, 16, org[5])

    # 4 Proud Grey Titanium Exoskeletal Clamp Ribs (protruding 1px top & bottom for non-flat silhouette!)
    for rx in (10, 23, 35, 48):
        # Top clamp (y=2..11)
        c.rect(rx, 2, rx + 4, 11, kur[1])
        c.rect(rx + 1, 3, rx + 3, 10, ibu[5])
        c.vline(rx + 1, 3, 10, ibu[6])
        c.hline(rx + 1, rx + 3, 10, whi[5])  # knuckle highlight
        c.px(rx + 2, 5, kur[2])              # top hex bolt
        c.px(rx + 2, 8, kur[2])
        # Front vertical rib (y=12..26)
        c.rect(rx, 12, rx + 4, 26, kur[1])
        c.vline(rx + 1, 12, 26, ibu[5])
        c.vline(rx + 2, 12, 26, ibu[4])
        c.vline(rx + 3, 12, 26, ibu[2])
        c.px(rx + 2, 15, kur[1])
        c.px(rx + 2, 23, kur[1])
        # Flared shock-absorber skid foot (y=26..29)
        c.rect(rx - 1, 27, rx + 5, 29, kur[1])
        c.rect(rx, 27, rx + 4, 28, ibu[4])
        c.hline(rx, rx + 3, 27, ibu[5])

    # Soft ground contact shadow under pod & skid gaps
    c.shadow_under(3, 62, 28, 30, asp[0])
    c.shadow_under(6, 60, 31, 31, asp[1])
    c.shadow_under(61, 62, 12, 27, asp[0])
    return c


# ---------------------------------------------------------------------------
# 3. sf-w02-crg-pallet (3x2 = 48x32, Class A)
# Low hover-sled pallet stacked with strapped silver alloy crates glowing blue underneath.
# ---------------------------------------------------------------------------
def make_crg_pallet() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    org = R["orange"]
    grn = R["green"]
    asp = R["asphalt"]

    # 1) Deck shadow & luminous blue magnetic levitation field (y=26..31)
    c.rect(4, 28, 44, 30, asp[0])
    c.hline(6, 42, 31, asp[1])
    c.rect(5, 27, 42, 29, nav[0])
    # Glowing blue anti-grav cushions under left, center, right hover pods
    for gx0, gx1 in ((5, 14), (19, 28), (33, 42)):
        c.rect(gx0, 27, gx1, 29, blu[2])
        c.hline(gx0 + 1, gx1 - 1, 27, blu[4])
        c.hline(gx0 + 1, gx1 - 1, 28, gls[5])
        c.hline(gx0 + 2, gx1 - 2, 27, gls[6])

    # 2) Hover-Sled Platform (floating at y=17..26, chamfered corners)
    c.rect(3, 18, 44, 25, kur[1])
    c.rect(2, 20, 45, 24, kur[1])
    # Visible 3/4 top rim of hover-sled deck (y=18..21)
    c.rect(4, 18, 43, 21, stl[3])
    c.hline(4, 43, 21, stl[5])
    # Front bumper skirt (y=22..25)
    c.rect(3, 22, 44, 24, kur[3])
    c.hline(3, 44, 22, ibu[4])
    # High-vis amber bumper corner tabs
    c.rect(3, 22, 6, 23, org[4])
    c.px(3, 22, org[5])
    c.rect(41, 22, 44, 23, org[3])
    # Center magnetic tow hitch
    c.rect(22, 22, 25, 25, stl[2])
    c.rect(23, 23, 24, 24, stl[5])
    # 3 Downward-firing hover thruster cowlings (y=25..26) with bright cyan cores
    for tx0, tx1 in ((6, 13), (20, 27), (34, 41)):
        c.rect(tx0, 25, tx1, 26, kur[1])
        c.hline(tx0 + 1, tx1 - 1, 25, ibu[4])
        c.hline(tx0 + 1, tx1 - 1, 26, gls[6])

    # 3) Asymmetric Stacked Brushed-Silver Alloy Crates (y=3..20)
    # Left Large Alloy Crate (x=5..25, y=3..20)
    c.rect(5, 3, 25, 20, ibu[1])
    # 3/4 Top Lid (y=3..9)
    c.rect(6, 4, 24, 8, cwh[4])
    c.hline(6, 24, 4, cwh[3])
    c.hline(6, 24, 9, whi[6])          # sunlit front lid crease
    c.frame(8, 5, 22, 7, cwh[2])       # stamped lid stiffener recess
    c.hline(9, 21, 6, whi[5])
    # Front Face (y=10..19)
    c.rect(6, 10, 24, 19, cwh[2])
    c.vline(6, 10, 19, cwh[4])
    c.hline(6, 24, 10, ibu[2])         # lid shadow
    c.rect(8, 12, 22, 18, cwh[3])
    # Recessed dark grip handles & cyan manifest tag
    c.rect(9, 13, 11, 14, kur[1])
    c.rect(19, 13, 21, 14, kur[1])
    c.rect(14, 15, 17, 17, gls[2])
    c.hline(14, 16, 15, gls[6])

    # Right Lower Wide Alloy Case (x=26..42, y=10..20)
    c.rect(26, 10, 42, 20, ibu[1])
    c.rect(27, 11, 41, 13, ibu[5])     # 3/4 top ledge visible around upper box
    c.hline(27, 41, 14, ibu[6])
    c.rect(27, 15, 41, 19, ibu[3])
    c.hline(28, 40, 17, ibu[2])
    c.px(30, 16, grn[5])               # green latch LED
    c.px(38, 16, grn[5])

    # Right Upper Compact Instrument Case (x=28..40, y=4..13)
    c.rect(28, 4, 40, 13, stl[1])
    c.rect(29, 5, 39, 8, whi[4])       # 3/4 top lid
    c.hline(29, 39, 5, whi[5])
    c.hline(29, 39, 8, whi[6])
    c.rect(29, 9, 39, 12, cwh[3])      # front face
    c.px(31, 10, kur[1])
    c.px(37, 10, kur[1])
    c.px(34, 10, gls[5])

    # 4) Twin Taut Orange Ratchet Cargo Straps wrapping 3/4 top & front faces
    # Left strap over Large Crate (x=12..13)
    c.rect(12, 3, 13, 9, org[4])
    c.vline(12, 4, 9, org[5])
    c.rect(12, 10, 13, 21, org[3])
    c.vline(12, 10, 21, org[4])
    c.rect(12, 16, 13, 17, stl[6])     # chrome ratchet tensioner buckle

    # Right strap over Upper + Lower Right Cases (x=33..34)
    c.rect(33, 4, 34, 8, org[4])
    c.vline(33, 5, 8, org[5])
    c.rect(33, 9, 34, 13, org[3])
    c.px(33, 13, org[5])               # step onto lower case ledge
    c.rect(33, 14, 34, 21, org[3])
    c.vline(33, 14, 21, org[4])
    c.rect(33, 17, 34, 18, stl[6])     # chrome ratchet buckle

    return c


# ---------------------------------------------------------------------------
# 4. sf-w02-crg-stack (2x2 = 32x32, Class A)
# Stacked interlocking sci-fi polymer cargo cases with green latch indicators.
# ---------------------------------------------------------------------------
def make_crg_stack() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    til = R["tile"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    grn = R["green"]
    gls = R["glass"]
    org = R["orange"]
    asp = R["asphalt"]

    # 1) Case A — Bottom-Left Slate-Titanium Polymer Case (x=1..18, y=13..29)
    c.rect(1, 13, 18, 29, til[0])
    # 3/4 Top Plane (y=14..18)
    c.rect(2, 14, 17, 18, til[4])
    c.hline(2, 17, 18, til[5])
    # Dark corner shock bumpers
    for bx0, bx1 in ((1, 3), (16, 18)):
        c.rect(bx0, 13, bx1, 15, kur[2])
        c.rect(bx0, 17, bx1, 19, kur[3])
        c.rect(bx0, 27, bx1, 29, kur[1])
    # Front Elevation (y=19..28)
    c.rect(2, 19, 17, 28, til[2])
    c.vline(2, 19, 27, til[3])
    c.hline(3, 16, 22, kur[1])         # lid seal groove
    c.rect(4, 24, 15, 27, til[3])      # embossed lower rib panel
    # Twin recessed latches with glowing green LEDs
    for lx in (5, 13):
        c.rect(lx, 21, lx + 1, 23, kur[1])
        c.px(lx, 22, grn[5])
        c.px(lx + 1, 22, grn[3])

    # 2) Case B — Bottom-Right Offset Dark-Polymer Case (x=15..30, y=15..30)
    c.rect(15, 15, 30, 30, kur[0])
    # 3/4 Top Plane (y=16..20)
    c.rect(16, 16, 29, 20, ibu[4])
    c.hline(16, 29, 16, ibu[5])
    c.hline(16, 29, 20, ibu[6])
    # Interlocking top stacking ribs
    c.hline(18, 27, 18, ibu[2])
    # Corner bumpers
    for bx0, bx1 in ((15, 17), (28, 30)):
        c.rect(bx0, 15, bx1, 17, kur[2])
        c.rect(bx0, 19, bx1, 21, kur[3])
        c.rect(bx0, 28, bx1, 30, kur[1])
    # Front Elevation (y=21..29)
    c.rect(16, 21, 29, 29, kur[3])
    c.vline(16, 21, 28, kur[4])
    c.hline(17, 28, 23, kur[1])
    # Barcode label & green latch LEDs
    c.rect(21, 25, 24, 27, whi[5])
    c.px(22, 26, kur[2])
    c.px(24, 25, org[4])
    for lx in (18, 26):
        c.rect(lx, 22, lx + 1, 24, kur[1])
        c.px(lx, 23, grn[5])
        c.px(lx + 1, 23, grn[3])

    # Cast shadow of Upper Case C onto lower cases
    c.hline(6, 17, 16, til[1])
    c.hline(16, 25, 17, kur[1])

    # 3) Case C — Top Interlocking Platinum-Titanium Supply Case (x=5..24, y=2..16)
    c.rect(5, 2, 24, 16, stl[0])
    # 3/4 Top Lid Plane (y=3..8 -> 6px deep, ~43% of case height)
    c.rect(6, 3, 23, 8, cwh[4])
    c.hline(6, 23, 3, whi[5])
    c.hline(6, 23, 8, whi[6])          # crisp sunlit front lid edge
    # 3 Parallel 3/4 Stiffening Ridges on Top Lid
    for rx0, rx1 in ((9, 11), (14, 15), (18, 20)):
        c.rect(rx0, 4, rx1, 7, whi[5])
        c.vline(rx1 + 1, 4, 7, cwh[2])
    # Corner molded polymer bumpers on Case C
    for bx0, bx1 in ((5, 7), (22, 24)):
        c.rect(bx0, 2, bx1, 4, kur[2])
        c.rect(bx0, 7, bx1, 9, kur[3])
        c.px(bx0 + 1, 8, ibu[5])
        c.rect(bx0, 14, bx1, 16, kur[2])
    # Front Elevation of Case C (y=9..15)
    c.rect(6, 9, 23, 15, cwh[2])
    c.vline(6, 9, 14, cwh[4])
    c.hline(7, 22, 11, kur[1])         # horizontal gasket seam
    # Center cyan tech badge & twin glowing green latches
    c.rect(13, 12, 16, 14, gls[2])
    c.hline(14, 15, 13, gls[6])
    for lx in (9, 19):
        c.rect(lx, 10, lx + 1, 12, kur[1])
        c.px(lx, 11, grn[5])
        c.px(lx + 1, 11, grn[4])

    # Ground contact shadow (bottom-right)
    c.shadow_under(3, 15, 29, 30, asp[0])
    c.shadow_under(16, 31, 30, 31, asp[0])
    c.shadow_under(18, 30, 31, 31, asp[1])
    c.shadow_under(31, 31, 20, 30, asp[0])
    return c


# ---------------------------------------------------------------------------
# 5. sf-w02-crg-scan (3x3 = 48x48, Class A)
# Industrial conveyor archway scanning passing cargo boxes with a pale cyan beam.
# ---------------------------------------------------------------------------
def make_crg_scan() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cwh = R["coolwhite"]
    whi = R["white"]
    til = R["tile"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    tea = R["teal"]
    nav = R["navy"]
    org = R["orange"]
    grn = R["green"]
    red = R["red"]
    asp = R["asphalt"]

    # 1) Ground Contact Shadow (y=43..47)
    c.rect(3, 44, 46, 46, asp[0])
    c.hline(6, 45, 47, asp[1])

    # 2) Conveyor Support Legs (left x=3..6, right x=41..44, y=36..45)
    for lx in (3, 41):
        c.rect(lx, 36, lx + 3, 44, stl[1])
        c.vline(lx + 1, 36, 43, stl[4])
        c.vline(lx + 2, 36, 43, stl[2])
        c.rect(lx - 1, 44, lx + 4, 45, kur[2])
        c.hline(lx, lx + 3, 44, stl[4])

    # 3) Left & Right Conveyor Roller Wings (x=1..12 and x=35..46, y=27..36)
    for wx0, wx1 in ((1, 12), (35, 46)):
        c.rect(wx0, 27, wx1, 36, kur[1])
        c.hline(wx0 + 1, wx1 - 1, 27, stl[5])  # rear guardrail top
        c.hline(wx0 + 1, wx1 - 1, 28, stl[2])
        # 3/4 Cylindrical Steel Rollers (y=29..32)
        for rx in range(wx0 + 1, wx1):
            if (rx % 2) == 0:
                c.vline(rx, 29, 32, stl[5])
                c.px(rx, 29, whi[5])
            else:
                c.vline(rx, 29, 32, kur[2])
        # Front Conveyor Frame Beam (y=33..36)
        c.hline(wx0 + 1, wx1 - 1, 33, stl[5])
        c.rect(wx0 + 1, 34, wx1 - 1, 35, til[3])
    # Direction chevrons & CLEAR LED on conveyor side rails
    c.px(5, 34, org[5])
    c.px(6, 34, org[4])
    c.px(9, 34, org[5])
    c.px(40, 34, grn[5])
    c.px(41, 34, grn[4])

    # Queued Small Parcel waiting on Left Entry Rollers (x=3..10, y=22..31)
    c.rect(3, 22, 10, 31, ibu[1])
    c.rect(4, 23, 9, 25, ibu[5])       # 3/4 box top
    c.hline(4, 9, 25, whi[5])
    c.rect(4, 26, 9, 30, ibu[3])       # box front
    c.rect(6, 27, 8, 28, org[4])       # orange parcel label

    # 4) Central X-Ray Scanner Archway Gantry (x=12..35, y=2..44)
    c.rect(12, 3, 35, 44, til[0])

    # 3/4 Gantry Roof Plane (y=3..12 -> 10px deep 3/4 top plane!)
    c.rect(13, 4, 34, 11, cwh[4])
    c.hline(13, 34, 4, cwh[3])
    c.hline(13, 34, 12, whi[6])        # crisp front roof bevel
    c.hline(13, 34, 13, til[1])        # eave shadow

    # Raised High-Voltage X-Ray Emitter Cowling on Roof (x=17..29, y=2..9)
    c.rect(17, 2, 29, 9, til[1])
    c.rect(18, 3, 28, 6, til[4])       # 3/4 top of emitter module
    c.hline(18, 28, 3, til[5])
    c.hline(18, 28, 6, whi[5])
    c.rect(18, 7, 28, 8, til[2])       # front louver face
    for vx in range(19, 28, 2):
        c.px(vx, 7, kur[0])
    c.rect(22, 4, 24, 5, org[4])       # radiation emitter caution plate

    # Roof Status Light Beacon Stack (x=31..33, y=1..6)
    c.rect(31, 1, 33, 6, kur[1])
    c.hline(31, 32, 2, gls[6])         # active scan cyan strobe
    c.hline(31, 32, 4, grn[5])         # power OK green strobe

    # Left Gantry Pillar (x=12..17, y=14..44) — Operator Console Side
    c.rect(13, 14, 17, 36, cwh[3])
    c.vline(13, 14, 36, cwh[5])        # sunlit left bevel
    # Built-in X-Ray Preview Screen (x=13..16, y=18..23)
    c.rect(13, 18, 16, 23, kur[1])
    c.rect(14, 19, 15, 22, gls[1])
    c.px(14, 20, gls[6])
    c.px(15, 20, tea[5])
    c.px(15, 21, gls[5])
    # Red Emergency Stop Button & Key Switch
    c.px(14, 25, red[4])
    c.px(15, 25, red[2])
    c.px(14, 27, grn[5])
    # Lower Left Armored Base Cabinet (y=37..43)
    c.rect(13, 37, 17, 43, til[2])
    c.vline(13, 37, 43, til[4])

    # Right Gantry Pillar (x=30..35, y=14..44) — Sensor & Radiation Warning Side
    c.rect(30, 14, 34, 36, cwh[2])
    c.vline(30, 14, 36, cwh[3])
    # Vertical Hazard Stripe Strip (x=32..33, y=18..25)
    for hy in range(18, 26):
        c.hline(32, 33, hy, org[4] if (hy % 2 == 0) else kur[1])
    # Vertical Cyan Beam Alignment Sensor Bar
    c.vline(31, 17, 31, gls[5])
    c.rect(30, 37, 34, 43, til[2])

    # Upper Header Lintel & Lower Conveyor Base across Archway (x=18..29)
    c.rect(18, 14, 29, 15, til[3])
    c.hline(18, 29, 14, cwh[4])
    c.rect(18, 36, 29, 43, til[2])
    c.hline(18, 29, 36, stl[4])
    # Louvered cooling grille in lower base
    for gy in (38, 40, 42):
        c.hline(20, 27, gy, kur[1])

    # 5) Shielded Scan Tunnel & Pale Cyan X-Ray Beam (x=18..29, y=16..35)
    c.rect(18, 16, 29, 35, nav[0])
    c.rect(19, 16, 28, 30, gls[0])
    # Dark lead radiation curtain strips at left/right tunnel mouths
    c.vline(18, 16, 33, kur[2])
    c.vline(29, 16, 33, kur[1])
    # Tunnel floor conveyor rollers (y=31..35)
    for rx in range(19, 29):
        c.vline(rx, 31, 34, stl[3] if (rx % 2 == 0) else kur[1])

    # Cargo Box inside Tunnel mid-scan (x=20..27, y=23..32)
    c.rect(20, 23, 27, 32, til[1])
    c.rect(21, 24, 26, 26, ibu[3])     # 3/4 top of box in dim tunnel
    c.rect(21, 27, 26, 31, ibu[2])     # front of box

    # Luminous Pale Cyan X-Ray Laser Curtain slicing through Tunnel & Box (x=22..26, y=16..35)
    # Soft outer cyan glow (x=22, 26)
    for y in range(16, 35):
        c.px(22, y, gls[3] if y < 23 else tea[3])
        c.px(26, y, gls[3] if y < 23 else tea[3])
    # Mid cyan laser sheet (x=23, 25)
    for y in range(16, 35):
        c.px(23, y, gls[5])
        c.px(25, y, gls[5])
    # Hot pale-cyan / white X-ray core slice (x=24) + wireframe highlights on scanned box!
    c.vline(24, 16, 34, gls[6])
    c.px(24, 16, whi[6])
    c.px(24, 24, whi[6])               # bright hit on top rear edge of box
    c.px(24, 26, whi[6])               # bright hit on front top crease of box
    c.px(24, 31, whi[6])               # bright hit on bottom edge of box
    c.hline(22, 26, 26, gls[6])        # glowing wireframe contour across box crease
    c.hline(21, 27, 34, gls[5])        # cyan laser line projected onto tunnel rollers

    return c


# ---------------------------------------------------------------------------
# 6. sf-w02-crg-scale (3x2 = 48x32, Class A)
# Reinforced steel weigh-station plate linked to a standing digital readout post.
# ---------------------------------------------------------------------------
def make_crg_scale() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    til = R["tile"]
    kur = R["kuro"]
    gls = R["glass"]
    tea = R["teal"]
    org = R["orange"]
    grn = R["green"]
    red = R["red"]
    asp = R["asphalt"]

    # 1) Low-Profile Reinforced Steel Weigh-Station Platform (x=1..33, y=13..29)
    c.rect(1, 13, 33, 28, kur[1])

    # 3/4 Flat Checkered Steel Weighing Deck (y=14..24 -> 11px deep!)
    c.rect(2, 14, 32, 24, stl[3])
    c.hline(2, 32, 14, stl[4])
    c.vline(2, 14, 24, stl[4])
    # Staggered diamond-tread steel texture across weighing plate
    for y in range(15, 24, 2):
        offset = 0 if ((y - 15) // 2) % 2 == 0 else 2
        for x in range(4 + offset, 31, 4):
            c.px(x, y, stl[5])
            c.px(x + 1, y, stl[2])
    # Painted white/cyan cargo center alignment L-brackets on deck
    c.hline(8, 10, 16, cwh[5])
    c.vline(8, 16, 18, cwh[5])
    c.hline(24, 26, 16, cwh[5])
    c.vline(26, 16, 18, cwh[5])
    c.hline(8, 10, 22, cwh[5])
    c.vline(8, 20, 22, cwh[5])
    c.hline(24, 26, 22, cwh[5])
    c.vline(26, 20, 22, cwh[5])

    # 4 Corner High-Vis Amber Bumper Load-Cell Guards
    for bx0, bx1 in ((1, 3), (31, 33)):
        c.rect(bx0, 13, bx1, 15, org[4])
        c.px(bx0, 13, org[5])
        c.rect(bx0, 23, bx1, 25, org[4])
        c.px(bx0, 23, org[5])

    # Beveled Front Drive-On Ramp Lip & Load-Cell Sensor Skirt (y=25..29)
    c.hline(2, 32, 25, stl[6])         # crisp sunlit front bevel crease
    c.hline(2, 32, 26, stl[4])         # sloped ramp face
    c.hline(2, 32, 27, stl[2])
    # Hazard ticks on front ramp edge
    for hx in (7, 13, 21, 27):
        c.px(hx, 26, org[4])
    # Recessed dark under-frame & 3 load-cell feet (y=28..29)
    c.hline(2, 32, 28, kur[0])
    for fx0, fx1 in ((2, 6), (15, 19), (28, 32)):
        c.rect(fx0, 28, fx1, 29, ibu[2])
        c.hline(fx0 + 1, fx1 - 1, 28, ibu[4])
        c.px((fx0 + fx1) // 2, 28, gls[5])  # active strain-gauge sensor LED

    # 2) Ribbed Armored Data Conduit Cable linking Platform to Post (x=33..37, y=24..27)
    c.rect(33, 25, 38, 27, kur[1])
    for cx in (34, 36):
        c.vline(cx, 25, 26, stl[4])

    # 3) Standing Digital Readout Kiosk Post (x=36..46, y=2..29)
    # Angled 3/4 Display Head (x=36..46, y=2..16)
    c.rect(36, 2, 46, 16, til[0])
    # 3/4 Top Hood (y=3..6)
    c.rect(37, 3, 45, 5, cwh[4])
    c.hline(37, 45, 6, whi[6])         # front visor lip
    c.px(44, 2, grn[5])                # top green READY beacon
    c.px(45, 2, grn[3])
    # Backlit Digital Weight Screen (x=37..45, y=7..12)
    c.rect(37, 7, 45, 12, kur[0])
    c.rect(38, 8, 44, 11, gls[0])
    # Crisp glowing cyan weight readout digits + unit indicator
    c.vline(39, 9, 10, gls[6])
    c.px(40, 9, gls[5])
    c.vline(41, 9, 10, gls[6])
    c.px(43, 9, tea[5])
    c.px(43, 10, gls[6])
    c.px(44, 8, org[4])                # tare LED
    # Angled Operator Keypad Shelf (x=37..45, y=13..15)
    c.rect(37, 13, 45, 15, stl[4])
    c.hline(37, 45, 15, stl[5])
    c.px(38, 14, grn[4])
    c.px(40, 14, whi[5])
    c.px(42, 14, whi[5])
    c.px(44, 14, red[4])

    # Steel Pedestal Column (x=39..43, y=17..26)
    c.rect(39, 17, 43, 26, til[1])
    c.vline(40, 17, 26, stl[5])
    c.vline(41, 17, 26, stl[3])
    c.vline(42, 17, 26, til[2])

    # Bolted Steel Floor Flange (x=37..45, y=27..29)
    c.rect(37, 27, 45, 29, kur[1])
    c.rect(38, 27, 44, 28, stl[4])
    c.px(38, 28, kur[1])
    c.px(44, 28, kur[1])

    # Soft ground contact shadow
    c.shadow_under(3, 35, 29, 30, asp[0])
    c.shadow_under(5, 34, 31, 31, asp[1])
    c.shadow_under(38, 47, 29, 30, asp[0])
    c.shadow_under(46, 47, 16, 28, asp[0])
    return c


# ---------------------------------------------------------------------------
# 7. sf-w02-crg-shelf (4x3 = 64x48, Class A)
# Tall industrial warehouse racking loaded with labeled sci-fi storage pods and drums.
# ---------------------------------------------------------------------------
def make_crg_shelf() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    til = R["tile"]
    blu = R["blue"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    kur = R["kuro"]
    org = R["orange"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    asp = R["asphalt"]

    # 1) Ground Contact Shadow (y=44..47)
    c.rect(4, 45, 62, 46, asp[0])
    c.hline(6, 61, 47, asp[1])

    # 2) Rear Racking Uprights & Diagonal Side Bracing (3/4 depth offset at y=3..43)
    for rx in (5, 32, 59):
        c.rect(rx, 3, rx + 1, 43, til[1])
    # Side truss cross-braces between front & rear posts (left x=4..5, right x=58..59)
    for ty in (8, 17, 22, 31, 36):
        c.hline(3, 5, ty, til[2])
        c.hline(58, 60, ty, til[2])

    # 3) Three 3/4 recessed Steel Grated Shelf Decks (before drawing cargo on each!)
    # Tier 3 top shelf deck (y=8..12)
    c.rect(4, 8, 59, 12, stl[2])
    c.hline(4, 59, 8, til[2])
    for gx in range(6, 58, 3):
        c.vline(gx, 9, 12, kur[2])
    # Tier 2 middle shelf deck (y=21..26)
    c.rect(4, 21, 59, 26, kur[1])
    c.hline(4, 59, 21, stl[2])
    # Tier 1 lower shelf deck (y=35..40)
    c.rect(4, 35, 59, 40, kur[1])
    c.hline(4, 59, 35, stl[2])

    # 4) TIER 3 CARGO (Top Shelf, breaking top skyline at y=1..12!)
    # Left Bay: Twin Standing Pressurized Cryo-Drums (x=7..14 and x=15..22, y=1..12)
    for dx in (7, 15):
        c.rect(dx, 2, dx + 6, 12, ibu[1])
        # 3/4 elliptical drum top (y=1..4)
        c.rect(dx + 1, 1, dx + 5, 4, cwh[4])
        c.hline(dx + 1, dx + 5, 4, whi[6])
        c.px(dx + 3, 2, org[4])        # brass pressure valve cap
        # Cylindrical front body with glowing cyan cryo-band
        c.rect(dx + 1, 5, dx + 5, 12, cwh[3])
        c.vline(dx + 1, 5, 12, whi[5])
        c.vline(dx + 5, 5, 12, ibu[3])
        c.hline(dx + 1, dx + 5, 7, gls[5])
        c.px(dx + 2, 7, gls[6])
    # Left Bay right slot: Compact dark-blue tech cube (x=23..29, y=5..12)
    c.rect(23, 5, 29, 12, blu[0])
    c.rect(24, 6, 28, 7, blu[4])
    c.rect(24, 8, 28, 12, blu[2])
    c.px(26, 9, grn[5])

    # Right Bay Top: Ribbed Orange Hazard Pod (x=34..46, y=2..12) + White Polymer Pod (x=48..55, y=4..12)
    c.rect(34, 2, 46, 12, org[0])
    c.rect(35, 3, 45, 6, org[4])       # 3/4 top
    c.hline(35, 45, 6, org[5])
    c.rect(35, 7, 45, 12, org[3])      # front
    c.vline(38, 2, 12, kur[2])         # clamp ribs
    c.vline(42, 2, 12, kur[2])
    c.px(40, 9, whi[6])

    c.rect(48, 4, 55, 12, stl[1])
    c.rect(49, 5, 54, 7, whi[5])
    c.rect(49, 8, 54, 12, cwh[3])
    c.hline(50, 53, 10, tea[4])

    # 5) TIER 2 CARGO (Middle Shelf, y=16..26)
    # Left Bay: 3 Modular Labeled Titanium Storage Pods (x=7..13, 15..21, 23..29)
    for idx_p, px0 in enumerate((7, 15, 23)):
        c.rect(px0, 17, px0 + 6, 26, ibu[1])
        c.rect(px0 + 1, 18, px0 + 5, 20, cwh[4])  # 3/4 pod top
        c.hline(px0 + 1, px0 + 5, 20, whi[5])
        c.rect(px0 + 1, 21, px0 + 5, 26, cwh[2])  # pod front
        c.rect(px0 + 2, 22, px0 + 4, 24, kur[2])  # dark label screen
        led = grn[5] if idx_p != 1 else gls[6]
        c.px(px0 + 3, 23, led)

    # Right Bay: Twin Cylindrical Blue-Slate Chemical Drums (x=35..43 and x=46..54, y=16..26)
    for dx in (35, 46):
        c.rect(dx, 16, dx + 8, 26, blu[0])
        c.rect(dx + 1, 17, dx + 7, 19, blu[4])    # 3/4 elliptical top
        c.hline(dx + 2, dx + 6, 19, blu[5])
        c.px(dx + 3, 18, kur[1])                  # drum bung cap
        c.px(dx + 5, 18, stl[5])
        c.rect(dx + 1, 20, dx + 7, 26, blu[3])    # cylindrical body
        c.vline(dx + 1, 20, 26, blu[4])
        c.vline(dx + 2, 20, 26, blu[4])
        c.vline(dx + 7, 20, 26, blu[1])
        c.hline(dx + 1, dx + 7, 22, stl[5])       # steel chime rolling ring
        c.rect(dx + 3, 24, dx + 5, 25, org[4])    # hazard label

    # 6) TIER 1 CARGO (Bottom Shelf, y=30..40)
    # Left Bay: Heavy Strapped Gunmetal Crate (x=7..20, y=31..40) + Amber Cable Spool (x=22..28, y=32..40)
    c.rect(7, 31, 20, 40, kur[0])
    c.rect(8, 32, 19, 34, ibu[4])
    c.hline(8, 19, 34, ibu[5])
    c.rect(8, 35, 19, 40, kur[3])
    c.vline(13, 32, 40, org[4])        # orange cargo strap
    c.px(13, 37, stl[5])

    c.rect(22, 32, 28, 40, kur[1])     # cable drum spool
    c.hline(23, 27, 32, stl[5])
    c.hline(23, 27, 40, stl[4])
    for cy in range(34, 40):
        c.hline(23, 27, cy, org[4] if (cy % 2 == 0) else org[3])

    # Right Bay: Twin Interlocking White-and-Teal Supply Boxes (x=34..44 and x=45..55, y=31..40)
    for bx in (34, 45):
        c.rect(bx, 31, bx + 10, 40, stl[1])
        c.rect(bx + 1, 32, bx + 9, 34, cwh[4])
        c.hline(bx + 1, bx + 9, 34, whi[5])
        c.rect(bx + 1, 35, bx + 9, 40, cwh[2])
        c.hline(bx + 2, bx + 8, 37, tea[3])
        c.px(bx + 3, 36, grn[5])
        c.px(bx + 7, 36, grn[5])

    # 7) Three Horizontal Safety-Orange Industrial Load Beams (drawn OVER cargo bases!)
    for by in (13, 27, 41):
        c.hline(4, 58, by, org[4])     # sunlit beam top edge
        c.hline(4, 58, by + 1, org[3]) # beam front face
        if by < 41:
            c.hline(5, 57, by + 2, kur[0])  # under-beam shelf shadow
        # White barcode slot labels on rack beams
        for lx in (15, 43):
            c.hline(lx, lx + 3, by, whi[6])
            c.px(lx + 2, by, kur[2])

    # 8) Three Front Structural Blue-Slate Uprights & Anchored Baseplates (x=2..4, 30..32, 57..59)
    for ux in (2, 30, 57):
        c.rect(ux, 3, ux + 2, 44, til[0])
        c.vline(ux + 1, 4, 43, til[4])
        c.px(ux + 1, 3, til[5])
        # Punched rack teardrop slots every 3px
        for hy in range(6, 42, 3):
            c.px(ux + 1, hy, til[1])
        # Heavy yellow-amber column base guard & bolted steel footplate (y=42..45)
        c.rect(ux, 42, ux + 2, 43, org[4])
        c.rect(ux - 1, 44, ux + 3, 45, stl[4])
        c.hline(ux - 1, ux + 3, 45, kur[2])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w02-crg-desk (3x2 = 48x32, Class A)
# Rugged metal shipping clerk podium with barcode scanner, manifest screen, and lamp.
# ---------------------------------------------------------------------------
def make_crg_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    til = R["tile"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    cre = R["cream"]
    kur = R["kuro"]
    gls = R["glass"]
    org = R["orange"]
    grn = R["green"]
    red = R["red"]
    asp = R["asphalt"]

    # 1) Main Podium Lower Body (x=4..43, y=16..28) + Recessed Center Bay
    c.rect(4, 16, 43, 28, til[0])
    # Left 2-Drawer Armored Cabinet (x=5..18, y=18..27)
    c.rect(5, 18, 18, 27, til[3])
    c.hline(6, 17, 22, til[0])         # drawer split seam
    c.hline(6, 17, 23, til[4])
    c.hline(10, 13, 20, stl[5])        # upper drawer pull
    c.hline(10, 13, 25, stl[5])        # lower drawer pull
    c.px(16, 19, grn[5])               # biometric lock green LED

    # Center Recessed Terminal / CPU Bay (x=19..30, y=18..27)
    c.rect(19, 18, 30, 27, kur[1])
    c.rect(20, 19, 29, 25, kur[2])
    c.hline(21, 28, 20, gls[5])        # glowing cyan data bus strip
    for vy in (22, 24):
        c.hline(21, 28, vy, kur[0])    # cooling vents
    c.hline(19, 30, 26, stl[3])        # stainless kick-plate

    # Right Storage Locker (x=31..42, y=18..27)
    c.rect(31, 18, 42, 27, til[2])
    c.frame(32, 19, 41, 26, til[3])
    c.vline(33, 21, 23, stl[5])        # vertical locker handle

    # High-Vis Hazard Corner Bumpers on Front Corners (x=4..5 and x=42..43, y=18..27)
    for hy in range(18, 28):
        col = org[4] if (hy % 2 == 0) else kur[1]
        c.px(4, hy, col)
        c.px(5, hy, col)
        c.px(42, hy, col)
        c.px(43, hy, col)

    # 4 Leveling Rubber/Steel Feet (y=28..29)
    for fx0, fx1 in ((5, 8), (15, 18), (30, 33), (39, 42)):
        c.rect(fx0, 28, fx1, 29, kur[1])
        c.hline(fx0 + 1, fx1 - 1, 28, stl[4])

    # 2) 3/4 Brushed-Steel Desktop Worktop Plane (x=3..44, y=8..16 -> 9px deep!)
    c.rect(3, 8, 44, 16, kur[1])
    c.rect(4, 9, 43, 15, stl[4])
    c.hline(4, 43, 9, stl[3])          # rear rubberized lip
    c.hline(4, 43, 10, stl[5])         # sunlit upper worktop plane
    c.hline(4, 43, 16, cwh[5])         # crisp front stainless bevel
    c.hline(4, 43, 17, kur[0])         # 1px under-desk overhang shadow

    # Warm illumination pool cast by gooseneck lamp on right side of desktop
    c.rect(35, 11, 40, 14, cre[5])
    c.px(37, 12, whi[6])

    # 3) Desktop Equipment:
    # (a) Left Widescreen Cargo Manifest Monitor (x=6..19, y=3..13)
    c.rect(11, 11, 14, 13, kur[2])     # monitor swivel base
    c.hline(9, 16, 13, stl[5])
    c.rect(6, 3, 19, 11, kur[1])       # rugged monitor housing
    c.hline(7, 18, 3, cwh[4])          # 3/4 top bezel
    c.rect(7, 4, 18, 10, gls[0])       # backlit screen
    c.hline(8, 17, 5, gls[6])          # bright cyan manifest title bar
    c.hline(8, 13, 7, gls[5])          # manifest row 1
    c.px(16, 7, grn[5])                # verified green check
    c.hline(8, 14, 9, gls[4])          # manifest row 2
    c.px(16, 9, org[4])                # pending amber check

    # (b) Center Flush Holo-Pad & Thermal Shipping Label Dispenser (x=21..30, y=9..14)
    c.rect(21, 11, 26, 14, kur[2])
    c.rect(22, 12, 25, 13, gls[5])     # glowing cyan manifest touch-pad
    c.px(22, 12, gls[6])
    # Compact orange label roll printer (x=27..30, y=9..13)
    c.rect(27, 9, 30, 13, kur[1])
    c.rect(28, 10, 29, 11, org[4])
    c.hline(28, 29, 12, whi[6])        # white shipping label tongue sticking out

    # (c) Handheld Laser Barcode Scanner in Cradle (x=32..36, y=7..13)
    c.rect(33, 11, 36, 13, kur[1])     # charging dock
    c.rect(32, 7, 35, 9, cwh[4])       # scanner head pointing down-left
    c.px(32, 7, whi[6])
    c.vline(34, 9, 11, kur[3])         # pistol grip handle
    c.px(31, 12, red[5])               # red laser standby dot on desk!
    c.px(31, 11, red[3])

    # (d) Articulated Gooseneck Task Lamp (x=37..43, y=2..14)
    c.rect(40, 12, 42, 14, kur[2])     # weighted lamp base
    c.px(41, 12, stl[5])
    c.vline(42, 4, 11, stl[5])         # chrome vertical gooseneck stem
    c.vline(43, 5, 11, kur[2])
    c.hline(39, 41, 3, stl[5])         # curved upper neck
    c.rect(37, 3, 40, 5, cwh[4])       # flared lamp hood
    c.hline(37, 39, 3, whi[6])
    c.hline(37, 39, 5, org[5])         # warm bright lamp bulb underside

    # Soft bottom-right ground contact shadow
    c.shadow_under(5, 45, 29, 30, asp[0])
    c.shadow_under(7, 44, 31, 31, asp[1])
    c.shadow_under(44, 45, 17, 28, asp[0])
    return c


# ---------------------------------------------------------------------------
# 9. sf-w02-crg-bar (3x2 = 48x32, Class A)
# Motorized safety gate post with striped security barrier arm.
# ---------------------------------------------------------------------------
def make_crg_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    org = R["orange"]
    ibu = R["ibushi"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    kur = R["kuro"]
    gls = R["glass"]
    grn = R["green"]
    red = R["red"]
    asp = R["asphalt"]

    # 1) Detached Floor Shadow directly under elevated Barrier Boom + Post shadows
    c.rect(16, 28, 41, 29, asp[0])     # crisp floating boom shadow on deck!
    c.hline(17, 40, 30, asp[1])

    # 2) Right-Hand Catch Fork Rest Post (x=41..46, y=14..29)
    # U-shaped padded catch fork (y=14..20)
    c.rect(41, 14, 46, 20, kur[1])
    c.vline(41, 14, 19, stl[4])
    c.vline(46, 14, 19, stl[3])
    c.rect(42, 14, 45, 18, kur[0])     # fork slot cradling the boom tip
    c.px(43, 20, red[4])               # safety reflector
    # Slim steel post & bolted foot flange (y=21..29)
    c.rect(42, 21, 45, 26, kur[1])
    c.vline(43, 21, 26, stl[5])
    c.vline(44, 21, 26, stl[3])
    c.rect(41, 27, 46, 29, kur[1])
    c.hline(42, 45, 27, stl[4])

    # 3) Horizontal Striped Security Barrier Boom Arm (x=13..44, y=13..19)
    c.hline(13, 44, 13, kur[1])        # rear top outline
    c.hline(13, 44, 19, kur[0])        # bottom outline
    for x in range(13, 45):
        # 3/4 Top Bevel of Boom (y=14..15) + Front Face (y=16..18) with aligned 45-deg stripes
        top_stripe = ((x - 13) // 3) % 2
        if top_stripe == 0:
            c.px(x, 14, org[5])
            c.px(x, 15, org[5])
        else:
            c.px(x, 14, kur[3])
            c.px(x, 15, kur[4])
        for y in (16, 17, 18):
            front_stripe = ((x - 13 + (y - 15)) // 3) % 2
            if front_stripe == 0:
                c.px(x, y, org[4] if y < 18 else org[3])
            else:
                c.px(x, y, kur[1] if y == 18 else kur[2])
    # Glowing red safety LEDs along underside of boom arm
    for rx in (19, 25, 31, 37, 43):
        c.px(rx, 19, red[4])
        c.px(rx, 18, red[5])

    # 4) Left Motorized Safety Gate Pedestal (x=2..14, y=2..29)
    # Amber Strobe Dome Beacon on Top (x=6..10, y=2..5)
    c.rect(6, 2, 10, 5, org[1])
    c.rect(7, 2, 9, 4, org[5])
    c.px(7, 2, whi[6])                 # bright strobe specular glint
    c.hline(6, 10, 5, kur[2])          # beacon collar

    # Pedestal Main Housing (x=2..14, y=6..26)
    c.rect(2, 6, 14, 26, kur[1])
    # 3/4 Top Cap Plane (y=6..11 -> 6px deep)
    c.rect(3, 7, 13, 10, org[4])
    c.hline(3, 13, 7, org[5])
    c.hline(3, 13, 11, whi[5])         # crisp front cap highlight
    # Front Elevation of Motor Housing (y=12..26)
    c.rect(3, 12, 13, 20, ibu[4])
    c.vline(3, 12, 25, org[4])         # left orange armor trim
    # RFID Badge Reader & Status LEDs on left side (x=4..5, y=14..18)
    c.rect(4, 14, 5, 17, kur[1])
    c.px(4, 15, gls[6])
    c.px(4, 17, grn[5])
    # Circular Servo Rotor Hub driving the Boom Arm (x=7..13, y=13..19)
    c.ellipse(10, 16, 3.2, 3.2, kur[0])
    c.ellipse(10, 16, 2.2, 2.2, stl[5])
    c.px(9, 15, whi[6])
    c.px(10, 16, kur[2])               # center rotor axle bolt
    # Lower Motor Service Panel (y=21..26)
    c.rect(4, 21, 13, 26, kur[3])
    for vy in (22, 24):
        c.hline(5, 11, vy, kur[1])

    # Heavy Bolted Steel Base Flange (x=1..15, y=27..29)
    c.rect(1, 27, 15, 29, kur[1])
    c.rect(2, 27, 14, 28, stl[4])
    c.hline(2, 13, 27, stl[5])
    c.px(2, 28, kur[1])
    c.px(14, 28, kur[1])

    # Ground contact shadow for left pedestal & right post
    c.shadow_under(2, 16, 29, 30, asp[0])
    c.shadow_under(4, 15, 31, 31, asp[1])
    c.shadow_under(42, 47, 29, 30, asp[0])
    return c


# ---------------------------------------------------------------------------
# 10. sf-w02-crg-track-dc (4x1 = 64x16, Class C, decal=True)
# Walkable recessed floor guide rail for automated warehouse cargo bots.
# ---------------------------------------------------------------------------
def make_crg_track_dc() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    pav = R["pavement"]
    stl = R["steel"]
    kur = R["kuro"]
    tar = R["tarmac"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    org = R["orange"]

    # Flat walkable floor decal (y=2..13, transparent north/south margins y=0..1 & y=14..15,
    # seamlessly tileable horizontally x=0..63, zero vertical wall, zero exterior drop shadow!)

    # Outer flush floor seam bevels
    c.hline(0, 63, 2, pav[1])
    c.hline(0, 63, 13, pav[1])

    # Upper flush steel kerb plate (y=3..4; y=4 is shaded inner downward step)
    c.hline(0, 63, 3, stl[3])
    c.hline(0, 63, 4, kur[2])

    # Lower flush steel kerb plate (y=11..12; y=11 catches top-left sun on inner step lip!)
    c.hline(0, 63, 11, stl[5])
    c.hline(0, 63, 12, stl[3])

    # Recessed dark AGV guide trench (y=5..10)
    c.rect(0, 5, 63, 10, kur[0])
    c.hline(0, 63, 6, tar[0])
    c.hline(0, 63, 9, tar[0])

    # Twin brushed-steel magnetic skate rails inside trench (y=5 and y=10)
    c.hline(0, 63, 5, stl[2])
    c.hline(0, 63, 10, stl[4])

    # Modular 16px track segments: expansion seams, rivets, amber zone ticks & sleeper coils
    for seg in range(4):
        sx = seg * 16
        # Expansion joints across flush kerb plates
        c.vline(sx, 2, 4, pav[0])
        c.vline(sx, 11, 13, pav[0])
        c.px(sx + 1, 3, stl[4])
        c.px(sx + 1, 12, stl[4])
        # Micro hex rivets on kerbs
        for rx in (sx + 3, sx + 12):
            c.px(rx, 3, pav[2])
            c.px(rx, 12, pav[2])
        # Flush high-vis amber AGV zone alignment ticks
        c.hline(sx + 7, sx + 8, 3, org[4])
        c.hline(sx + 7, sx + 8, 12, org[3])

        # Transverse inductive sleeper coils inside recessed trench (every 8px)
        for tx in (sx + 4, sx + 12):
            c.vline(tx, 6, 9, kur[2])
            c.vline(tx + 1, 6, 9, til[1])

        # Central Luminous Cyan Optical Navigation Strip (y=7..8)
        # Segmented guide bar + bright waypoint transponder node
        c.rect(sx + 1, 7, sx + 5, 8, gls[4])
        c.hline(sx + 2, sx + 4, 7, gls[5])
        # Waypoint node at sx + 7..8
        c.rect(sx + 7, 7, sx + 8, 8, tea[5])
        c.px(sx + 7, 7, gls[6])
        # Second optical dash at sx + 10..14
        c.rect(sx + 10, 7, sx + 14, 8, gls[4])
        c.hline(sx + 11, sx + 13, 7, gls[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w02-crg-cont-bl", 4, 2, "Class A", make_crg_cont_bl),
    ("sf-w02-crg-cont-or", 4, 2, "Class A", make_crg_cont_or),
    ("sf-w02-crg-pallet", 3, 2, "Class A", make_crg_pallet),
    ("sf-w02-crg-stack", 2, 2, "Class A", make_crg_stack),
    ("sf-w02-crg-scan", 3, 3, "Class A", make_crg_scan),
    ("sf-w02-crg-scale", 3, 2, "Class A", make_crg_scale),
    ("sf-w02-crg-shelf", 4, 3, "Class A", make_crg_shelf),
    ("sf-w02-crg-desk", 3, 2, "Class A", make_crg_desk),
    ("sf-w02-crg-bar", 3, 2, "Class A", make_crg_bar),
    ("sf-w02-crg-track-dc", 4, 1, "Class C (decal)", make_crg_track_dc),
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
        "SF02 Hangar, Cargo & Outpost - Batch sf02_b02 Cargo Bay, Containers & Racks (4x QA + 1x | hunter-gate.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 37, 49, 255),
            outline=(58, 66, 84, 255),
        )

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
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 61, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(84, 94, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 50, 64, 255),
            outline=(88, 98, 122, 255),
        )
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
