#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF01 batch sf01_b10.

Slug: sf01_bridge_medbay_lab / Batch: sf01_b10
Title: 우주선 복도·에어록·격벽·안내 표지 (10)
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


def _find_repo_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json").exists():
            return p
    raise FileNotFoundError("Could not locate repo root containing hunter-gate.json")


REPO_ROOT = _find_repo_root(BATCH_DIR)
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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
# 1. sf-w01-cor-bulkhd (3x3 = 48x48, Class A)
# Heavy octagonal titanium bulkhead blast door with glowing cyan lock indicator.
# ---------------------------------------------------------------------------
def make_cor_bulkhd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    tea = R["teal"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Chamfered outer bulkhead silhouette (x=2..45, y=2..45)
    for y in range(2, 45):
        if y == 2:
            x0, x1 = 5, 42
        elif y == 3:
            x0, x1 = 4, 43
        elif y in (4, 44):
            x0, x1 = 3, 44
        else:
            x0, x1 = 2, 45
        c.hline(x0, x1, y, kur[0])

    # 3/4 Top Lintel Slab (y=3..9 -> 7px deep top plane + front bevel)
    for y, (x0, x1) in [(3, (5, 42)), (4, (4, 43)), (5, (3, 44)), (6, (3, 44)), (7, (3, 44)), (8, (3, 44))]:
        c.hline(x0, x1, y, stl[4])
        c.hline(x0, min(x1, 26), y, stl[5])  # top-left light gradient
    c.hline(5, 42, 3, stl[3])  # rear top bevel
    c.hline(3, 30, 9, ibu[7])  # crisp 1px front brow highlight (left-mid)
    c.hline(31, 44, 9, ibu[6])  # front brow highlight (right)
    c.hline(3, 44, 10, kur[1])  # 2px deep lintel overhang shadow
    c.hline(3, 44, 11, kur[2])

    # Hydraulic accumulator pods & cross-conduit mounted on top slab
    for px0, px1 in [(9, 19), (28, 38)]:
        c.rect(px0, 4, px1, 7, kur[2])
        c.hline(px0 + 1, px1 - 1, 4, stl[3])
        c.hline(px0 + 1, px1 - 1, 5, ibu[6])
        c.hline(px0 + 1, px1 - 1, 6, stl[4])
    c.hline(20, 27, 5, ibu[6])
    c.hline(20, 27, 6, kur[2])
    c.px(18, 6, gls[5])
    c.px(29, 6, gls[5])
    for rx in (7, 23, 24, 40):
        c.px(rx, 8, stl[3])

    # Left & Right Hydraulic Jamb Pillars (x=3..9 and x=38..44, y=10..43)
    # Left jamb (sunlit side)
    c.rect(3, 10, 9, 43, stl[4])
    c.vline(3, 10, 43, stl[5])
    c.vline(4, 10, 43, ibu[6])
    c.vline(9, 11, 42, kur[2])
    # Exposed hydraulic piston bay on left jamb (x=5..7, y=13..37)
    c.rect(5, 13, 7, 37, kur[1])
    c.vline(5, 14, 36, stl[4])
    c.vline(6, 14, 36, ibu[7])
    for cy in (14, 24, 34):
        c.rect(5, cy, 7, cy + 2, kur[3])
        c.hline(5, 7, cy, ibu[5])

    # Right jamb (cooler shaded side)
    c.rect(38, 10, 44, 43, stl[2])
    c.vline(38, 11, 42, stl[4])  # inner cheek catches top-left light!
    c.vline(43, 10, 43, stl[3])
    c.vline(44, 10, 43, kur[2])
    # Exposed hydraulic piston bay on right jamb (x=40..42, y=13..37)
    c.rect(40, 13, 42, 37, kur[1])
    c.vline(41, 14, 36, ibu[6])
    c.vline(42, 14, 36, stl[3])
    for cy in (14, 24, 34):
        c.rect(40, cy, 42, cy + 2, kur[2])
        c.hline(40, 42, cy, stl[4])

    # Diagonal orange/dark hazard bumper blocks at base of both jambs (y=39..43)
    for bx0 in (3, 39):
        for hy in range(39, 44):
            for hx in range(bx0, bx0 + 6):
                stripe = ((hx + hy) // 2) % 2 == 0
                c.px(hx, hy, ora[4] if (stripe and bx0 == 3) else (ora[3] if stripe else kur[1]))
        c.hline(bx0, bx0 + 5, 38, kur[1])

    # Recessed Octagonal Doorway Opening (x=10..37, y=11..41)
    c.rect(10, 11, 37, 41, kur[1])

    # Twin Interlocking Blast Door Leaves (x=11..23 left, x=24..36 right, y=15..40)
    c.rect(11, 15, 23, 40, stl[3])
    c.rect(24, 15, 36, 40, kur[4])
    # Top-left highlight bevels on door panels
    c.hline(12, 22, 16, stl[5])
    c.vline(12, 16, 39, stl[4])
    c.hline(25, 35, 16, stl[4])

    # Horizontal structural armor ribs on leaves (y=19..20 and y=33..34)
    for ry in (19, 33):
        c.hline(12, 22, ry, kur[2])
        c.hline(12, 22, ry + 1, stl[5])
        c.hline(25, 35, ry, kur[2])
        c.hline(25, 35, ry + 1, stl[4])

    # Recessed armor sub-panels
    c.rect(13, 17, 20, 18, kur[3])
    c.rect(27, 17, 34, 18, kur[3])
    c.rect(13, 35, 20, 38, kur[3])
    c.hline(13, 20, 38, stl[4])
    c.rect(27, 35, 34, 38, kur[2])
    c.hline(27, 34, 38, stl[3])

    # Interlocking jagged central blast seam (x=23..24)
    for sy in range(15, 41):
        offset = 1 if (sy // 3) % 2 == 0 else 0
        c.px(23 - offset, sy, kur[0])
        c.px(24 - offset, sy, stl[5])

    # Four heavy octagonal doorway corner gussets (clipping corners of aperture)
    for d in range(6):
        # Top-left gusset
        c.hline(10, 15 - d, 11 + d, kur[2])
        c.px(15 - d, 11 + d, stl[2])
        # Top-right gusset
        c.hline(32 + d, 37, 11 + d, kur[2])
        c.px(32 + d, 11 + d, stl[3])
        # Bottom-left gusset
        c.hline(10, 15 - d, 41 - d, kur[2])
        c.px(15 - d, 41 - d, stl[4])
        # Bottom-right gusset
        c.hline(32 + d, 37, 41 - d, kur[2])
        c.px(32 + d, 41 - d, stl[5])
    for gx, gy in [(11, 12), (36, 12), (11, 40), (36, 40)]:
        c.px(gx, gy, ibu[5])

    # Overhead Status Transom above door leaves (x=17..30, y=12..14)
    c.rect(17, 12, 30, 14, kur[0])
    c.hline(19, 28, 13, gls[5])
    c.hline(21, 26, 13, gls[6])
    c.px(18, 13, tea[4])
    c.px(29, 13, tea[4])

    # Horizontal Hydraulic Locking Dogs extending left/right from central lock (y=25..28)
    c.rect(12, 25, 18, 28, kur[2])
    c.hline(12, 18, 26, stl[5])
    c.hline(12, 18, 27, stl[3])
    c.rect(29, 25, 35, 28, kur[2])
    c.hline(29, 35, 26, stl[4])
    c.hline(29, 35, 27, kur[3])
    # Cyan lock-bolt engaged pips
    c.rect(14, 26, 15, 27, gls[6])
    c.rect(32, 26, 33, 27, gls[5])

    # Central Octagonal Rotary Lock Housing & Glowing Cyan Core (x=18..29, y=21..32)
    for dy, span in enumerate([3, 4, 5, 6, 6, 6, 6, 6, 6, 5, 4, 3]):
        ly = 21 + dy
        c.hline(24 - span, 23 + span, ly, kur[1])
    for dy, span in enumerate([2, 3, 4, 5, 5, 5, 5, 5, 4, 3]):
        ly = 22 + dy
        col = stl[5] if dy < 4 else (stl[4] if dy < 7 else kur[3])
        c.hline(24 - span, 23 + span, ly, col)
    # Recessed cyan glow well & luminous cyan lock ring
    for dy, span in enumerate([2, 3, 4, 4, 4, 4, 3, 2]):
        ly = 23 + dy
        c.hline(24 - span, 23 + span, ly, gls[1])
    # Bright cyan octagonal lock indicator ring
    ring_pts = [
        (22, 23), (23, 23), (24, 23), (25, 23),
        (21, 24), (26, 24),
        (20, 25), (20, 26), (20, 27), (20, 28),
        (27, 25), (27, 26), (27, 27), (27, 28),
        (21, 29), (26, 29),
        (22, 30), (23, 30), (24, 30), (25, 30),
    ]
    for rx, ry in ring_pts:
        c.px(rx, ry, gls[5])
    for rx, ry in [(22, 23), (23, 23), (21, 24), (20, 25), (20, 26)]:
        c.px(rx, ry, gls[6])
    # Central cyan lock core
    c.rect(22, 25, 25, 28, tea[4])
    c.rect(23, 26, 24, 27, gls[6])

    # 3/4 Armored Deck Threshold Sill (x=8..39, y=41..45)
    c.rect(8, 41, 39, 45, kur[0])
    c.hline(9, 38, 41, stl[5])  # visible horizontal 3/4 sill tread
    c.hline(9, 38, 42, stl[4])
    for tx in range(11, 38, 3):
        c.px(tx, 42, stl[3])  # non-slip deck tread grooves
    c.hline(9, 38, 43, ibu[6])  # crisp front threshold bevel
    c.hline(19, 28, 43, gls[5])  # glowing cyan threshold center strip
    c.hline(9, 38, 44, kur[2])  # armored front riser

    # Bottom-right contact shadow
    c.shadow_under(4, 46, 45, 46, asp[0])
    c.shadow_under(6, 45, 47, 47, asp[1])
    return c


# ---------------------------------------------------------------------------
# 2. sf-w01-cor-eva-rk (3x3 = 48x48, Class A)
# Illuminated white-and-orange EVA spacesuit alcove with helmets and oxygen packs.
# ---------------------------------------------------------------------------
def make_cor_eva_rk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    ora = R["orange"]
    gls = R["glass"]
    til = R["tile"]
    grn = R["green"]
    red = R["red"]
    asp = R["asphalt"]

    # Outer cabinet silhouette with chamfered upper corners (x=2..45, y=2..45)
    c.hline(4, 43, 2, cwh[0])
    c.hline(3, 44, 3, cwh[0])
    c.rect(2, 4, 45, 45, kur[0])

    # 3/4 Aerospace-White Roof Plane (y=3..9 -> 7px deep top plane + front lip)
    c.hline(4, 43, 3, cwh[3])
    c.rect(3, 4, 44, 8, wht[4])
    c.rect(3, 5, 28, 8, wht[5])  # top-left sunlit bias
    c.hline(3, 34, 9, wht[6])  # crisp 1px front crown lip
    c.hline(35, 44, 9, wht[5])
    c.hline(3, 44, 10, kur[1])  # 1px eave overhang shadow

    # Roof-mounted life-support O2 scrubber & umbilical manifolds
    for mx0, mx1 in [(7, 19), (28, 40)]:
        c.rect(mx0, 4, mx1, 7, stl[2])
        c.rect(mx0 + 1, 5, mx1 - 1, 6, stl[4])
        c.hline(mx0 + 1, mx1 - 1, 5, ibu[6])
        c.rect(mx1 - 3, 5, mx1 - 2, 6, ora[4])  # safety-orange O2 valve cap
    c.hline(20, 27, 5, ibu[6])
    c.hline(20, 27, 6, stl[2])

    # Safety-Orange EVA Fascia Header Band (x=3..44, y=11..13)
    c.rect(3, 11, 44, 13, ora[3])
    c.hline(3, 32, 11, ora[4])
    c.hline(3, 20, 11, ora[5])
    c.hline(3, 44, 13, ora[1])
    # Bay ID digital badges ("EVA-1" / "EVA-2")
    for bx0 in (8, 28):
        c.rect(bx0, 11, bx0 + 11, 12, kur[1])
        for dx in (1, 3, 5, 8, 10):
            c.px(bx0 + dx, 12, gls[6] if dx < 7 else ora[5])

    # Aerospace-white vertical structural pillars & center divider (y=11..39)
    # Left pillar (x=3..5)
    c.vline(3, 11, 39, wht[5])
    c.vline(4, 11, 39, wht[4])
    c.vline(5, 14, 39, cwh[2])
    # Center divider mullion (x=23..24)
    c.vline(23, 14, 39, wht[4])
    c.vline(24, 14, 39, cwh[2])
    c.px(23, 23, grn[5])
    c.px(23, 25, gls[6])
    # Right pillar (x=42..44)
    c.vline(42, 14, 39, cwh[4])  # inner cheek catches top-left light
    c.vline(43, 11, 39, cwh[3])
    c.vline(44, 11, 39, cwh[2])

    # Twin Illuminated Recessed Alcoves: Bay 1 (x=6..22) & Bay 2 (x=25..41), y=14..39
    for ax0, ax1 in [(6, 22), (25, 41)]:
        # Overhead cleanroom LED light diffuser
        c.hline(ax0, ax1, 14, gls[6])
        c.hline(ax0, ax1, 15, gls[4])
        # Deep illuminated slate-blue alcove back wall
        c.rect(ax0, 16, ax1, 39, til[1])
        c.hline(ax0, ax1, 16, gls[2])
        c.vline(ax0, 16, 39, til[0])  # left inner wall shadow
        for ry in (22, 29, 35):
            c.hline(ax0 + 1, ax1, ry, til[2])

    # --- BAY 1 (x=6..22): Full Hanging White-and-Orange EVA Spacesuit ---
    # EVA Bubble Helmet (x=11..17, y=16..21)
    c.rect(12, 16, 16, 21, wht[5])
    c.rect(11, 17, 17, 20, wht[4])
    c.hline(12, 15, 16, wht[6])
    c.px(14, 16, ora[4])  # orange commander stripe
    # Reflective Gold Solar Visor (x=12..16, y=17..20)
    c.rect(12, 17, 16, 20, ora[3])
    c.rect(12, 17, 15, 19, ora[4])
    c.px(13, 17, ora[5])
    c.px(12, 17, wht[6])  # crisp visor glint
    c.hline(12, 16, 21, stl[3])  # neck disconnect ring

    # Hard Upper Torso, Safety-Orange Shoulder Yoke & Arms (y=22..30)
    c.rect(9, 22, 19, 24, ora[3])  # safety-orange shoulder pads
    c.hline(9, 15, 22, ora[4])
    c.px(10, 22, ora[5])
    c.rect(10, 24, 18, 30, wht[4])  # white armored chest torso
    c.vline(11, 24, 29, wht[5])
    c.vline(18, 24, 30, cwh[2])
    # Chest Display & Control Module (DCM)
    c.rect(12, 25, 16, 28, stl[2])
    c.hline(12, 16, 25, ibu[5])
    c.px(13, 26, gls[6])
    c.px(15, 26, red[4])
    c.hline(13, 15, 27, grn[4])
    # Articulated Suit Arms & Gloves (x=8..9 and x=19..20)
    c.rect(8, 24, 9, 30, wht[5])
    c.hline(8, 9, 27, ora[4])  # wrist band
    c.rect(8, 30, 9, 31, kur[3])  # left EVA glove
    c.rect(19, 24, 20, 30, cwh[3])
    c.hline(19, 20, 27, ora[3])
    c.rect(19, 30, 20, 31, kur[2])  # right EVA glove

    # Waist Ring, Suit Legs & Magnetic Boots (y=30..38)
    c.hline(11, 17, 30, stl[3])
    # Left suit leg (x=11..13) & Right suit leg (x=15..17)
    c.rect(11, 31, 13, 36, wht[4])
    c.vline(11, 31, 36, wht[5])
    c.hline(11, 13, 34, ora[4])  # knee stripe
    c.rect(15, 31, 17, 36, cwh[3])
    c.vline(15, 31, 36, wht[4])
    c.hline(15, 17, 34, ora[3])
    # EVA Boots (y=37..38)
    c.rect(10, 37, 13, 38, kur[3])
    c.px(11, 37, stl[4])
    c.rect(15, 37, 18, 38, kur[2])
    c.px(16, 37, stl[3])

    # --- BAY 2 (x=25..41): Spare Helmet Shelf + PLSS Pack & Twin O2 Tanks ---
    # Mid-shelf (y=23..24)
    c.hline(25, 41, 23, ibu[6])  # sunlit 3/4 shelf edge
    c.hline(25, 41, 24, kur[1])

    # Upper Shelf: Spare White/Orange EVA Helmet (x=27..33, y=16..22) + Rebreather Unit (x=35..40)
    c.rect(28, 16, 32, 21, wht[5])
    c.rect(27, 17, 33, 20, wht[4])
    c.hline(28, 31, 16, wht[6])
    c.hline(27, 33, 17, ora[4])  # orange brow band
    # Cyan-tinted helmet visor
    c.rect(28, 18, 32, 20, gls[3])
    c.rect(28, 18, 30, 19, gls[5])
    c.px(28, 18, gls[6])
    c.hline(28, 32, 22, stl[3])  # helmet stand ring
    # Emergency Comms / Rebreather module on right of shelf (x=35..40, y=17..22)
    c.rect(35, 18, 40, 22, stl[3])
    c.hline(35, 40, 18, ora[4])
    c.px(36, 17, ibu[6])  # antenna
    c.rect(36, 20, 38, 21, gls[5])
    c.px(39, 20, grn[5])

    # Lower Shelf (y=25..38): PLSS Oxygen Life-Support Pack + Twin Pressurized O2 Cylinders
    # PLSS Backpack (x=26..33, y=26..37)
    c.rect(26, 26, 33, 37, wht[4])
    c.vline(26, 26, 37, wht[5])
    c.vline(33, 26, 37, cwh[2])
    c.rect(26, 26, 33, 28, ora[3])  # safety-orange top cap
    c.hline(26, 31, 26, ora[5])
    c.rect(28, 30, 31, 34, stl[2])  # recessed telemetry core
    c.hline(28, 31, 31, gls[6])
    c.px(29, 33, grn[5])
    c.px(30, 33, ora[4])
    # Coiled black air hose connecting pack to O2 tanks
    c.px(34, 34, kur[1])
    c.px(34, 35, kur[1])

    # Twin Pressurized O2 Cylinders (x=35..37 and x=38..40, y=26..37)
    for tx in (35, 38):
        c.px(tx + 1, 26, ora[4])  # brass/orange top valve
        c.rect(tx, 27, tx + 2, 29, grn[4])  # green medical/breathing O2 shoulder dome
        c.px(tx, 27, grn[5])
        c.rect(tx, 30, tx + 2, 37, wht[4])
        c.vline(tx, 30, 37, wht[5])
        c.vline(tx + 2, 30, 37, cwh[2])
        c.hline(tx, tx + 2, 33, kur[2])  # steel mounting clamp strap

    # 3/4 Protruding Base Step Grating & Toe-Kick Plinth (x=2..45, y=40..45)
    c.hline(3, 44, 40, ibu[6])  # sunlit 3/4 step front-top lip
    c.hline(3, 44, 41, stl[4])
    for gx in range(5, 43, 2):
        c.px(gx, 41, kur[2])  # perforated airlock floor grate slots
    c.rect(3, 42, 44, 44, cwh[2])
    c.hline(3, 44, 42, cwh[4])
    # Orange corner safety markers & cyan base LEDs
    c.rect(4, 43, 6, 44, ora[3])
    c.rect(41, 43, 43, 44, ora[3])
    c.hline(12, 16, 43, gls[5])
    c.hline(31, 35, 43, gls[5])

    # Bottom-right contact shadow
    c.shadow_under(4, 46, 45, 46, asp[0])
    c.shadow_under(6, 45, 47, 47, asp[1])
    return c


# ---------------------------------------------------------------------------
# 3. sf-w01-cor-bench (3x2 = 48x32, Class A)
# Sleek cantilevered metallic corridor bench with padded slate cushion.
# ---------------------------------------------------------------------------
def make_cor_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    til = R["tile"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow underneath cantilevered ends & pedestal feet
    c.rect(5, 26, 45, 28, asp[0])
    c.hline(7, 44, 29, asp[1])
    c.px(5, 26, None)
    c.px(45, 26, None)

    # Low Aerodynamic Brushed-Titanium Lumbar Backrest Rail (x=6..41, y=5..9)
    c.hline(8, 39, 5, stl[1])
    c.hline(7, 40, 6, ibu[7])  # sunlit top of bolster rail
    c.hline(6, 41, 7, ibu[5])
    c.hline(7, 40, 8, stl[1])
    for sx in (11, 23, 35):
        c.px(sx, 9, ibu[6])
        c.px(sx + 1, 9, kur[2])

    # Wide 3/4 Seat Deck & Padded Slate Cushions (x=2..45, y=10..17 -> 8px deep visible top!)
    for y, (x0, x1) in [
        (10, (4, 43)),
        (11, (3, 44)),
        (12, (2, 45)),
        (13, (2, 45)),
        (14, (2, 45)),
        (15, (2, 45)),
        (16, (2, 45)),
        (17, (3, 44)),
    ]:
        c.hline(x0, x1, y, stl[0])
        c.hline(x0 + 1, x1 - 1, y, ibu[5] if y <= 14 else stl[4])
    # Top-left rim highlight on metallic seat tray
    c.hline(5, 42, 10, stl[3])
    c.px(3, 12, ibu[7])
    c.px(3, 13, ibu[7])

    # Three Ergonomic Padded Slate-Blue Seat Cushions (x=5..16, x=18..29, x=31..42, y=11..16)
    for cx0, cx1 in [(5, 16), (18, 29), (31, 42)]:
        c.rect(cx0, 11, cx1, 16, til[4])
        c.hline(cx0 + 1, cx1 - 1, 11, til[5])  # sunlit upper bolster
        c.hline(cx0, cx1 - 1, 12, til[5])
        c.vline(cx0, 11, 15, til[5])
        c.vline(cx1, 12, 16, til[3])
        c.hline(cx0 + 1, cx1 - 1, 16, til[6])  # crisp front cushion roll highlight
        # Subtle quilted stitch dimples
        c.px(cx0 + 3, 13, til[3])
        c.px(cx0 + 8, 13, til[3])
        c.px(cx0 + 4, 14, til[5])
        c.px(cx0 + 9, 14, til[5])

    # Deep cushion divider channels
    for dx in (17, 30):
        c.vline(dx, 11, 16, til[1])

    # Recessed glowing cyan accent welt along front edge of cushion tray
    c.hline(6, 41, 17, gls[5])
    c.hline(18, 29, 17, gls[6])

    # Sculpted Cantilevered Metallic Front Apron / Under-Beam (y=18..21)
    c.hline(3, 34, 18, ibu[7])  # gleaming chrome front nose
    c.hline(35, 44, 18, ibu[6])
    c.px(2, 17, kur[1])
    c.px(45, 17, kur[1])
    c.hline(4, 43, 19, stl[4])
    c.hline(4, 24, 19, ibu[5])
    c.hline(7, 40, 20, stl[2])
    # Under-seat cyan courtesy glow bar at center
    c.hline(19, 28, 20, gls[5])
    c.hline(21, 26, 20, gls[6])
    c.hline(9, 38, 21, kur[1])

    # Twin Cantilevered Angled Titanium Pedestal Struts (x=11..16 and x=31..36, y=21..27)
    # Notice ends x=2..9 and x=38..45 overhang freely in air!
    for lx0 in (11, 31):
        c.rect(lx0, 21, lx0 + 5, 25, stl[3])
        c.vline(lx0, 21, 25, kur[0])
        c.vline(lx0 + 1, 21, 25, ibu[6])  # lit left strut edge
        c.vline(lx0 + 4, 21, 25, kur[2])
        c.vline(lx0 + 5, 21, 25, kur[0])
        # Flared 3/4 bolted floor anchor footplate (y=25..27)
        c.hline(lx0 - 1, lx0 + 6, 25, ibu[6])
        c.hline(lx0 - 1, lx0 + 6, 26, stl[4])
        c.px(lx0, 26, ibu[7])
        c.px(lx0 + 5, 26, kur[2])
        c.hline(lx0 - 1, lx0 + 6, 27, kur[0])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w01-cor-kiosk (2x3 = 32x48, Class A)
# Free-standing slim white-and-cyan wayfinding map terminal displaying deck directories.
# ---------------------------------------------------------------------------
def make_cor_kiosk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    nav = R["navy"]
    blu = R["blue"]
    tea = R["teal"]
    ora = R["orange"]
    asp = R["asphalt"]

    # 3/4 Top Crown Plane (x=6..25, y=3..8 -> 6px deep top surface!)
    c.hline(8, 23, 3, cwh[0])
    c.hline(7, 24, 4, wht[4])
    c.px(6, 4, cwh[0])
    c.px(25, 4, cwh[0])
    c.rect(5, 5, 26, 8, cwh[0])
    c.rect(6, 5, 25, 7, wht[4])
    c.rect(6, 5, 19, 7, wht[5])  # top-left sunlit crown
    # Flush glowing cyan beacon bar inset into top plane
    c.rect(11, 5, 20, 6, gls[3])
    c.hline(12, 19, 5, gls[6])
    c.hline(12, 19, 6, gls[5])
    # Crisp 1px front brow highlight & eave shadow
    c.hline(6, 21, 8, wht[6])
    c.hline(22, 25, 8, wht[5])
    c.hline(6, 25, 9, kur[1])

    # Upper Touchscreen Body & Aerospace-White Side Bezels (x=5..26, y=9..29)
    c.rect(5, 9, 26, 29, kur[0])
    # Left lit white cheek & Right shaded white cheek
    c.vline(6, 10, 29, wht[5])
    c.vline(25, 10, 29, cwh[3])

    # Wayfinding Header Strip (x=7..24, y=10..12)
    c.rect(7, 10, 24, 12, nav[0])
    c.rect(8, 10, 10, 11, gls[5])  # cyan compass icon badge
    c.px(9, 11, gls[6])
    c.hline(12, 21, 11, wht[5])  # header title bar
    c.px(23, 11, tea[5])

    # Large Illuminated Wayfinding Touchscreen (x=7..24, y=13..29)
    c.rect(7, 13, 24, 29, gls[2])  # outer 1px glowing screen frame
    c.rect(8, 14, 23, 28, gls[0])  # deep dark glass display

    # Left Screen Pane (x=9..16, y=15..24): Station Ring & Corridor Schematic Map
    c.frame(9, 16, 15, 22, gls[4])  # main station ring corridor
    c.hline(10, 14, 15, gls[5])  # north bridge deck node
    c.vline(12, 16, 23, gls[5])  # central spine corridor
    c.hline(9, 16, 19, gls[5])  # cross-corridor axis
    c.px(15, 17, tea[5])  # medbay/bio sector node
    c.px(12, 19, ora[5])  # pulsing orange "YOU ARE HERE" beacon!
    c.px(11, 23, blu[5])  # airlock node

    # Right Screen Pane (x=18..22, y=15..24): Color-Coded Deck Directory Rows
    directory_rows = [
        (15, gls[6], wht[6]),
        (18, tea[5], gls[5]),
        (21, ora[4], wht[5]),
        (23, blu[5], gls[4]),
    ]
    for ry, dot_col, bar_col in directory_rows:
        c.px(18, ry, dot_col)
        c.hline(20, 22, ry, bar_col)

    # Bottom Interactive Quick-Select Touch Buttons (y=26..27)
    c.rect(9, 26, 12, 27, gls[5])
    c.hline(9, 11, 26, gls[6])
    c.rect(14, 26, 17, 27, blu[4])
    c.rect(19, 26, 22, 27, gls[3])

    # Subtle diagonal glass reflection glint
    c.px(9, 14, gls[4])
    c.px(8, 15, gls[4])

    # 3/4 Protruding Interactive Wrist-Rest & NFC Keycard Scanner Ledge (x=4..27, y=30..34)
    c.rect(4, 30, 27, 34, kur[0])
    c.hline(5, 26, 30, wht[5])
    c.hline(5, 26, 31, wht[5])
    c.hline(5, 18, 31, wht[6])
    c.hline(5, 26, 32, cwh[4])
    # Glowing cyan NFC palm/keycard pad & physical audio button on ledge
    c.rect(19, 31, 23, 32, gls[4])
    c.hline(20, 22, 31, gls[6])
    c.rect(8, 31, 10, 31, blu[4])
    c.hline(5, 26, 33, wht[6])  # crisp 1px front lip
    c.hline(6, 25, 34, kur[1])  # under-ledge shadow

    # Tapered White-and-Titanium Lower Pedestal (x=6..25, y=35..41)
    c.rect(6, 35, 25, 41, kur[0])
    c.rect(7, 35, 24, 41, cwh[3])
    c.rect(7, 35, 10, 41, wht[4])  # sunlit left face
    c.vline(24, 35, 41, cwh[2])  # shaded right face
    # Twin vertical cyan accent LED strips along pedestal flanks
    c.vline(8, 35, 41, gls[6])
    c.vline(23, 35, 41, gls[5])
    # Brushed-steel service access panel with cooling louvers
    c.rect(11, 36, 20, 40, stl[3])
    for ly in (37, 39):
        c.hline(12, 19, ly, kur[2])

    # 3/4 Heavy Beveled Titanium Floor Baseplate (x=4..27, y=42..45)
    c.hline(5, 26, 42, kur[0])
    c.rect(4, 42, 27, 45, kur[0])
    c.hline(5, 26, 42, ibu[6])  # visible 3/4 base top step
    c.hline(5, 26, 43, stl[4])
    c.hline(5, 18, 43, stl[5])
    c.hline(5, 26, 44, kur[2])  # dark steel front riser

    # Bottom-right contact shadow
    c.shadow_under(5, 28, 45, 46, asp[0])
    c.shadow_under(7, 27, 47, 47, asp[1])
    return c


# ---------------------------------------------------------------------------
# 5. sf-w01-cor-trash (1x2 = 16x32, Class A)
# Clean brushed-steel waste compactor bin with illuminated blue recycling icon.
# ---------------------------------------------------------------------------
def make_cor_trash() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    blu = R["blue"]
    gls = R["glass"]
    grn = R["green"]
    asp = R["asphalt"]

    # 3/4 Brushed-Steel Compactor Top Lid (x=2..13, y=4..10 -> 7px deep!)
    c.hline(4, 11, 4, stl[0])
    c.hline(3, 12, 5, stl[0])
    c.rect(2, 6, 13, 28, stl[0])
    c.px(2, 28, None)
    c.px(13, 28, None)

    # Sunlit top deck plane (y=5..9)
    c.hline(4, 11, 5, ibu[6])
    c.rect(3, 6, 12, 9, ibu[5])
    c.rect(3, 6, 7, 9, ibu[6])  # top-left bright brushed metal
    c.vline(12, 6, 9, stl[4])
    # Automatic recessed dark sensor waste chute flap (x=5..10, y=6..8)
    c.rect(5, 6, 10, 8, kur[1])
    c.hline(5, 10, 7, kur[3])
    c.hline(5, 9, 8, stl[3])
    c.px(11, 6, grn[5])  # optical auto-open ready LED
    # Crisp 1px front lid highlight & collar seam
    c.hline(3, 9, 10, ibu[7])
    c.hline(10, 12, 10, ibu[6])
    c.hline(3, 12, 11, kur[1])

    # Cylindrical/Chamfered Brushed-Steel Front Body (x=3..12, y=12..25)
    body_cols = [stl[4], ibu[6], ibu[7], ibu[5], ibu[5], ibu[4], stl[4], stl[3], stl[2], kur[3]]
    for idx, col in enumerate(body_cols):
        c.vline(3 + idx, 12, 25, col)

    # Compactor fill/compression LED bar (x=5..10, y=13..14)
    c.rect(5, 13, 10, 14, kur[1])
    c.hline(5, 8, 13, gls[6])
    c.px(9, 13, blu[4])

    # Illuminated Blue Recycling Icon Emblem (x=5..10, y=16..22)
    c.rect(5, 16, 10, 22, blu[0])
    c.frame(4, 16, 11, 22, stl[3])
    c.vline(4, 16, 22, ibu[5])
    c.rect(5, 17, 10, 21, blu[1])
    # Crisp glowing blue/cyan triangular 3-arrow loop
    c.px(7, 17, gls[6])
    c.px(8, 17, gls[5])
    c.px(6, 18, gls[6])
    c.px(9, 18, blu[5])
    c.px(5, 19, blu[5])
    c.px(10, 19, blu[4])
    c.px(5, 20, gls[5])
    c.px(10, 20, gls[5])
    c.hline(6, 9, 21, gls[6])
    c.px(9, 21, blu[5])
    # Dark center hollow of triangle so loop reads cleanly at 1x
    c.rect(7, 19, 8, 20, blu[0])

    # Lower Compactor Kickbase & Foot Pedal (y=25..28)
    c.hline(3, 12, 25, kur[1])
    c.rect(3, 26, 12, 27, kur[2])
    c.vline(3, 26, 27, kur[3])
    c.hline(6, 9, 27, ibu[6])  # brushed chrome foot override bar
    c.hline(4, 11, 28, kur[0])

    # Bottom-right contact shadow
    c.shadow_under(3, 14, 28, 29, asp[0])
    c.shadow_under(4, 13, 30, 30, asp[1])
    return c


# ---------------------------------------------------------------------------
# 6. sf-w01-cor-window (3x2 = 48x32, Class A, hang=true)
# Reinforced hexagonal spaceship hull viewport framing deep starry space.
# ---------------------------------------------------------------------------
def make_cor_window() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    nav = R["navy"]
    gls = R["glass"]
    blu = R["blue"]
    wht = R["white"]
    ora = R["orange"]

    def outer_span(y: int) -> tuple[int, int]:
        if y < 14:
            d = 14 - y
        elif y > 17:
            d = y - 17
        else:
            d = 0
        ins = (d * 2) // 3
        return 2 + ins, 45 - ins

    # 1. Outer Hexagonal Titanium Armor Frame (y=3..28) — clean wall mount (no floor shadow)
    for y in range(3, 29):
        x0, x1 = outer_span(y)
        c.hline(x0, x1, y, kur[0])
        if 4 <= y <= 27:
            # Top-left lit armor gradient across hexagonal hull frame
            base = stl[5] if y <= 6 else (stl[4] if y <= 16 else stl[3])
            c.hline(x0 + 1, x1 - 1, y, base)
            # Left cheek brightest, right cheek shaded
            c.hline(x0 + 1, min(x1 - 1, x0 + 5), y, ibu[6] if y <= 17 else stl[4])
            c.hline(max(x0 + 1, x1 - 5), x1 - 1, y, stl[3] if y <= 10 else stl[2])

    # Crisp 3/4 top outer brow highlight along upper hexagonal bevel (y=4..5)
    x0_4, x1_4 = outer_span(4)
    c.hline(x0_4 + 1, x1_4 - 1, 4, ibu[6])
    x0_5, x1_5 = outer_span(5)
    c.hline(x0_5 + 2, x1_5 - 6, 5, ibu[7])

    # Hull armor rivets around hexagonal perimeter
    rivets = [
        (12, 5), (19, 5), (28, 5), (35, 5),
        (5, 13), (5, 18), (42, 13), (42, 18),
        (12, 26), (19, 26), (28, 26), (35, 26),
    ]
    for rx, ry in rivets:
        c.px(rx, ry, kur[2])
        c.px(rx + 1, ry, ibu[6])

    # 2. Inner Hexagonal Viewport Aperture (y=7..24)
    def inner_span(y: int) -> tuple[int, int]:
        ox0, ox1 = outer_span(y)
        return ox0 + 5, ox1 - 5

    for y in range(7, 25):
        ix0, ix1 = inner_span(y)
        c.hline(ix0 - 1, ix1 + 1, y, kur[1])
        if y == 7:
            # Deep recessed upper hull soffit shadow
            c.hline(ix0, ix1, y, kur[0])
        elif y == 8:
            c.hline(ix0, ix1, y, kur[1])
        elif y == 22:
            # 3/4 Sunlit Interior Armored Window Sill (y=22..24 -> 3px deep sill plane!)
            c.hline(ix0, ix1, y, stl[3])
        elif y == 23:
            c.hline(ix0, ix1, y, stl[5])
            c.hline(ix0 + 1, ix0 + 14, y, ibu[6])
            c.px(17, y, gls[5])
            c.px(30, y, gls[5])
        elif y == 24:
            c.hline(ix0, ix1, y, ibu[7])  # crisp front inner sill edge
        else:
            # Deep Starry Cosmos (y=9..21)
            c.hline(ix0, ix1, y, nav[0])

    # Subtle diagonal cosmic nebula drift inside space viewport (y=9..21)
    for y in range(9, 22):
        ix0, ix1 = inner_span(y)
        for x in range(ix0, ix1 + 1):
            band = x + y * 2
            if 44 <= band <= 54:
                c.px(x, y, gls[0])
            if 47 <= band <= 51 and (x + y) % 2 == 0:
                c.px(x, y, nav[1])

    # Distant Ringed Crescent Planet on right side of viewport (cx=32, cy=14.5)
    c.ellipse(32, 14.5, 3.3, 3.3, nav[1])
    for px, py, pcol in [
        (30, 12, gls[5]), (31, 12, gls[5]), (32, 12, blu[4]),
        (29, 13, gls[6]), (30, 13, gls[5]), (31, 13, blu[4]), (32, 13, blu[2]),
        (29, 14, gls[5]), (30, 14, blu[4]), (31, 14, blu[3]),
        (29, 15, blu[4]), (30, 15, blu[3]),
        (30, 16, blu[2]),
    ]:
        c.px(px, py, pcol)
    # Tilted orbital ring sweeping across planet
    ring_pixels = [
        (26, 17, gls[3]), (27, 16, gls[5]), (28, 16, gls[6]),
        (29, 15, gls[6]), (30, 15, gls[5]), (31, 14, gls[5]),
        (32, 14, gls[6]), (33, 13, gls[6]), (34, 13, gls[5]),
        (35, 12, gls[5]), (36, 12, gls[4]), (37, 11, gls[3]),
    ]
    for rx, ry, rcol in ring_pixels:
        c.px(rx, ry, rcol)

    # Crisp Twinkling Stars & 4-Point Cross Star
    c.px(15, 13, wht[6])
    for sx, sy in [(14, 13), (16, 13), (15, 12), (15, 14)]:
        c.px(sx, sy, gls[5])
    stars = [
        (10, 16, wht[6]), (12, 10, gls[5]), (19, 18, wht[5]),
        (21, 11, wht[6]), (24, 15, ora[5]), (25, 19, gls[5]),
        (38, 17, wht[6]), (36, 19, blu[5]), (18, 14, blu[5]),
    ]
    for sx, sy, scol in stars:
        c.px(sx, sy, scol)

    # Subtle double-pane armored glass glint near left corner
    for gx, gy in [(9, 13), (10, 12), (11, 11)]:
        c.px(gx, gy, gls[2])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w01-cor-pillar (2x3 = 32x48, Class A)
# Beveled titanium structural column inlaid with vertical cyan LED light strips.
# ---------------------------------------------------------------------------
def make_cor_pillar() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    ora = R["orange"]
    wht = R["white"]
    asp = R["asphalt"]

    # 1. 3/4 Beveled Octagonal Capital Top Plane (x=4..27, y=2..9 -> 8px deep octagonal top!)
    cap_spans = [
        (2, 9, 22),
        (3, 7, 24),
        (4, 5, 26),
        (5, 4, 27),
        (6, 4, 27),
        (7, 5, 26),
        (8, 7, 24),
        (9, 9, 22),
    ]
    for y, x0, x1 in cap_spans:
        c.hline(x0, x1, y, kur[0])
        if 3 <= y <= 8:
            c.hline(x0 + 1, x1 - 1, y, stl[5])
            c.hline(x0 + 1, min(x1 - 1, 16), y, ibu[6])  # top-left sunlit metal
    # Crisp front octagonal brow highlight along lower 3 edges of top face (y=7..9)
    c.px(5, 7, ibu[7])
    c.px(6, 7, ibu[7])
    c.px(25, 7, ibu[6])
    c.px(26, 7, stl[4])
    c.px(7, 8, ibu[7])
    c.px(8, 8, ibu[7])
    c.px(23, 8, ibu[6])
    c.px(24, 8, ibu[5])
    c.hline(9, 18, 9, ibu[7])
    c.hline(19, 22, 9, ibu[6])

    # Recessed structural bolt socket & cyan conduit hub on top face (x=10..21, y=4..7)
    c.rect(10, 4, 21, 7, kur[2])
    c.rect(11, 5, 20, 6, stl[3])
    for bx, by in [(11, 4), (20, 4), (11, 7), (20, 7)]:
        c.px(bx, by, ibu[6])
    c.rect(15, 5, 16, 6, gls[6])  # central power bus glow

    # Capital collar shadow under octagonal top (y=10..11)
    c.rect(5, 10, 26, 11, kur[1])
    c.vline(5, 8, 11, kur[0])
    c.vline(26, 8, 11, kur[0])
    c.hline(7, 8, 9, kur[1])
    c.hline(23, 24, 9, kur[1])

    # 2. 3-Facet Beveled Titanium Column Shaft (x=5..26, y=11..38)
    for y in range(11, 39):
        c.px(5, y, stl[0])
        # Left 45-deg beveled cheek (bright top-left light)
        c.px(6, y, stl[5])
        c.px(7, y, ibu[6])
        c.px(8, y, ibu[5])
        # Left vertical cyan LED channel (x=9..10)
        c.px(9, y, gls[6] if y < 30 else gls[5])
        c.px(10, y, gls[3])
        # Center front structural face (x=11..20)
        c.hline(11, 15, y, stl[4])
        c.hline(16, 20, y, stl[3])
        # Right vertical cyan LED channel (x=21..22)
        c.px(21, y, gls[3])
        c.px(22, y, gls[5] if y < 26 else gls[4])
        # Right 45-deg beveled cheek (cool shadow)
        c.px(23, y, stl[2])
        c.px(24, y, kur[3])
        c.px(25, y, kur[2])
        c.px(26, y, kur[0])

    # Capital overhang top row shadow across shaft (y=11)
    c.hline(6, 25, 11, kur[1])
    c.px(9, 11, gls[4])
    c.px(22, 11, gls[3])

    # Structural compression joint rings & LED retaining clamps (y=19..20 and y=29..30)
    for jy in (19, 29):
        c.hline(6, 8, jy, stl[3])
        c.hline(6, 8, jy + 1, ibu[7])
        c.hline(11, 20, jy, kur[1])
        c.hline(11, 20, jy + 1, stl[5])
        c.hline(23, 25, jy, kur[1])
        c.hline(23, 25, jy + 1, stl[3])
        # Clamp bridges straddling the LED channels
        c.rect(9, jy, 10, jy + 1, kur[2])
        c.px(9, jy + 1, ibu[5])
        c.rect(21, jy, 22, jy + 1, kur[2])
        c.px(21, jy + 1, stl[4])

    # Center diagnostic / sector ID stencil plate (x=13..18, y=23..26)
    c.rect(13, 23, 18, 26, kur[2])
    c.hline(13, 18, 23, kur[1])
    c.px(14, 24, ora[4])
    c.hline(16, 17, 24, wht[5])
    c.hline(14, 17, 25, gls[4])

    # 3. 3/4 Flared Octagonal Heavy Base Plinth (x=3..28, y=39..45)
    # Visible 3/4 sloped collar step (y=39..41)
    c.hline(4, 27, 39, kur[0])
    c.hline(5, 9, 39, ibu[6])
    c.hline(10, 21, 39, stl[5])
    c.hline(22, 26, 39, stl[3])
    c.px(9, 39, gls[5])  # cyan LED wash onto collar!
    c.px(22, 39, gls[4])

    c.hline(3, 28, 40, kur[0])
    c.hline(4, 9, 40, ibu[7])
    c.hline(10, 21, 40, ibu[5])
    c.hline(22, 27, 40, stl[3])

    # Three vertical octagonal base facets (y=41..44)
    for by in range(41, 45):
        bx0 = 3 if by < 44 else 5
        bx1 = 28 if by < 44 else 26
        c.hline(bx0, bx1, by, kur[0])
        c.hline(bx0 + 1, 9, by, stl[4] if by == 41 else stl[3])
        c.hline(10, 21, by, kur[3] if by < 44 else kur[2])
        c.hline(22, bx1 - 1, by, kur[2] if by < 44 else kur[1])
    c.hline(10, 21, 41, stl[4])  # front octagonal lip
    # Anchor bolt pockets on base
    for ax in (7, 12, 19, 24):
        c.px(ax, 42, kur[1])
        c.px(ax, 43, ibu[5] if ax < 20 else stl[3])
    c.hline(8, 23, 45, kur[0])

    # Bottom-right contact shadow
    c.shadow_under(5, 29, 44, 46, asp[0])
    c.shadow_under(7, 28, 47, 47, asp[1])
    return c


# ---------------------------------------------------------------------------
# 8. sf-w01-cor-sign (3x1 = 48x16, Class A, hang=true)
# Hanging illuminated deck sign with directional arrows and sector icons.
# ---------------------------------------------------------------------------
def make_cor_sign() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    nav = R["navy"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    ora = R["orange"]
    wht = R["white"]

    # Twin Ceiling Suspension Struts & Mounting Flanges (x=8..13 and x=34..39, y=0..3)
    for fx0 in (8, 34):
        c.rect(fx0, 0, fx0 + 5, 1, kur[0])
        c.hline(fx0 + 1, fx0 + 4, 0, stl[5])
        c.hline(fx0 + 1, fx0 + 4, 1, stl[3])
        c.rect(fx0 + 1, 2, fx0 + 4, 3, kur[0])
        c.vline(fx0 + 2, 2, 3, ibu[6])
        c.vline(fx0 + 3, 2, 3, kur[2])

    # 3/4 Sign Housing Top Beam (x=2..45, y=3..6 -> 4px visible top plane!)
    c.hline(4, 43, 3, kur[0])
    # Preserve suspension strut tie-ins at y=3
    c.px(10, 3, ibu[6])
    c.px(11, 3, stl[3])
    c.px(36, 3, ibu[6])
    c.px(37, 3, stl[3])

    c.hline(3, 44, 4, kur[0])
    c.hline(4, 43, 4, stl[5])
    c.hline(4, 28, 4, ibu[6])

    c.rect(2, 5, 45, 14, kur[0])
    c.hline(3, 44, 5, stl[4])
    c.hline(3, 25, 5, stl[5])
    for jx in (16, 31):
        c.px(jx, 4, stl[3])
        c.px(jx, 5, stl[3])
    # Crisp 1px front brow highlight
    c.hline(3, 32, 6, ibu[7])
    c.hline(33, 44, 6, ibu[6])

    # Illuminated Sign Face & Titanium Endcaps (y=7..14)
    c.vline(3, 7, 13, stl[4])
    c.vline(44, 7, 13, kur[2])
    c.rect(4, 7, 43, 13, nav[0])
    c.hline(4, 43, 7, gls[1])  # inner upper bezel shadow
    # Center divider bar
    c.vline(23, 7, 13, kur[2])
    c.vline(24, 7, 13, stl[3])

    # --- Left Directional Zone (x=5..22, y=8..12) ---
    # Glowing Cyan Left Arrow (<--) at x=6..10, y=8..12
    for ax, ay, acol in [
        (8, 8, gls[6]), (9, 8, gls[5]),
        (7, 9, gls[6]), (8, 9, gls[5]),
        (6, 10, gls[6]), (7, 10, gls[6]), (8, 10, gls[6]), (9, 10, gls[5]), (10, 10, gls[5]),
        (7, 11, gls[5]), (8, 11, gls[5]),
        (8, 12, gls[5]), (9, 12, gls[4]),
    ]:
        c.px(ax, ay, acol)

    # Medbay / Bio Sector Emerald Cross Badge (x=12..16, y=8..12)
    c.rect(12, 8, 16, 12, tea[1])
    c.vline(14, 8, 12, tea[5])
    c.hline(12, 16, 10, tea[5])
    c.px(14, 10, grn[5])

    # Sector pixel text bars (x=18..21)
    c.hline(18, 21, 9, wht[6])
    c.hline(18, 20, 11, gls[4])

    # --- Right Directional Zone (x=25..42, y=8..12) ---
    # Airlock / Hangar Amber-Orange Portal Icon (x=26..30, y=8..12)
    c.rect(26, 8, 30, 12, ora[1])
    c.frame(26, 8, 30, 12, ora[4])
    c.hline(27, 29, 8, ora[5])
    c.px(28, 10, wht[6])

    # Sector pixel text bars (x=32..35)
    c.hline(32, 35, 9, wht[6])
    c.hline(33, 35, 11, gls[4])

    # Glowing Cyan Right Arrow (-->) at x=37..41, y=8..12
    for ax, ay, acol in [
        (38, 8, gls[5]), (39, 8, gls[6]),
        (39, 9, gls[5]), (40, 9, gls[6]),
        (37, 10, gls[5]), (38, 10, gls[5]), (39, 10, gls[6]), (40, 10, gls[6]), (41, 10, gls[6]),
        (39, 11, gls[5]), (40, 11, gls[5]),
        (38, 12, gls[4]), (39, 12, gls[5]),
    ]:
        c.px(ax, ay, acol)

    # Bottom frame & glowing cyan under-strip (y=14..15)
    c.hline(3, 44, 14, kur[2])
    c.hline(11, 36, 14, gls[5])
    c.hline(17, 30, 14, gls[6])
    c.hline(4, 43, 15, kur[0])
    c.px(2, 14, None)
    c.px(45, 14, None)
    return c


# ---------------------------------------------------------------------------
# 9. sf-w01-cor-exting (1x2 = 16x32, Class A, hang=true)
# Wall-mounted red-and-white emergency fire-suppression and oxygen kit box.
# ---------------------------------------------------------------------------
def make_cor_exting() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    red = R["red"]
    wht = R["white"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    gls = R["glass"]
    grn = R["green"]
    ora = R["orange"]

    # Top emergency strobe beacon (x=4..5, y=2..3)
    c.rect(4, 2, 5, 3, ora[4])
    c.px(4, 2, ora[5])

    # 3/4 Wall-Cabinet Top Plane (x=2..13, y=3..7 -> 5px deep!)
    c.hline(3, 12, 3, red[0])
    c.px(4, 3, ora[5])
    c.px(5, 3, red[3])
    c.rect(2, 4, 13, 27, kur[0])
    c.hline(3, 12, 28, red[0])

    # Sunlit crimson-and-white top roof slab (y=4..6)
    c.rect(3, 4, 12, 6, wht[5])
    c.vline(3, 4, 6, red[4])
    c.vline(12, 4, 6, red[3])
    c.hline(4, 8, 4, wht[4])
    # Crisp 1px front brow highlight (y=7) & overhang shadow (y=8)
    c.hline(4, 11, 7, wht[6])
    c.px(3, 7, red[5])
    c.px(12, 7, red[4])
    c.hline(3, 12, 8, red[1])

    # Upper Crimson Emergency Header Band (x=3..12, y=9..10)
    c.rect(3, 9, 12, 10, red[3])
    c.vline(3, 9, 10, red[4])
    c.rect(7, 9, 8, 10, wht[6])  # crisp white safety badge

    # Clean Aerospace-White Side Stiles (y=11..25)
    c.vline(3, 11, 25, wht[5])
    c.vline(12, 11, 25, cwh[3])
    # Silver quick-release cabinet latch on right frame
    c.px(12, 18, ibu[7])
    c.px(12, 19, ibu[5])

    # Recessed Break-Glass Equipment Window (x=4..11, y=11..25)
    c.rect(4, 11, 11, 25, gls[2])
    c.rect(4, 12, 11, 24, gls[0])

    # Item 1 (Left, x=4..7): Red Fire Extinguisher Cylinder
    c.px(6, 13, ibu[6])  # chrome valve lever
    c.px(6, 14, ibu[5])
    c.px(7, 14, grn[5])  # micro pressure gauge
    c.vline(4, 15, 22, kur[2])  # discharge hose
    c.rect(5, 15, 7, 24, red[3])
    c.vline(5, 15, 24, red[4])
    c.px(5, 16, red[5])
    c.vline(7, 15, 24, red[2])
    c.hline(5, 7, 18, wht[5])  # white safety band on extinguisher

    # Item 2 (Right, x=9..10): Emergency O2 Breathing Mask & Cylinder
    c.rect(9, 13, 10, 15, ora[4])  # hanging orange O2 mask cup
    c.px(9, 13, ora[5])
    c.px(9, 15, gls[5])  # clear breathing tube
    c.px(10, 16, gls[4])
    c.rect(9, 17, 10, 18, grn[4])  # green O2 tank dome
    c.px(9, 17, grn[5])
    c.rect(9, 19, 10, 24, wht[5])  # white O2 cylinder body
    c.vline(10, 19, 24, cwh[3])

    # Diagonal break-glass reflection glint
    c.px(5, 12, gls[6])
    c.px(4, 13, gls[5])

    # Lower Crimson Emergency Footer Band (x=3..12, y=26..27)
    c.rect(3, 26, 12, 27, red[3])
    c.vline(3, 26, 27, red[4])
    for hx in (5, 8, 11):
        c.px(hx, 27, wht[5])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w01-cor-guide-dc (3x1 = 48x16, Class C, decal=true)
# Walkable recessed floor light strip showing crisp cyan directional chevrons.
# ---------------------------------------------------------------------------
def make_cor_guide_dc() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    tea = R["teal"]

    # Flush walkable recessed titanium deck channel (x=1..46, y=3..12)
    # No elevated vertical box or drop shadow — lies 100% flat in deck plating!
    spans = {
        3: (3, 44),
        4: (2, 45),
        5: (1, 46),
        6: (1, 46),
        7: (1, 46),
        8: (1, 46),
        9: (1, 46),
        10: (1, 46),
        11: (2, 45),
        12: (3, 44),
    }
    for y, (x0, x1) in spans.items():
        c.hline(x0, x1, y, stl[2])

    # Recessed bevel shading (top inner edge shaded, bottom inner bevel catches top-left light)
    c.hline(3, 44, 4, kur[2])
    c.hline(3, 44, 11, stl[4])
    # Flush titanium end mounting plates & deck bolts
    c.rect(2, 5, 4, 10, stl[3])
    c.rect(43, 5, 45, 10, stl[3])
    for bx, by in [(3, 6), (3, 9), (44, 6), (44, 9)]:
        c.px(bx, by, kur[2])

    # Smoked dark acrylic recessed light trough (x=5..42, y=5..10)
    c.rect(5, 5, 42, 10, gls[1])
    c.hline(5, 42, 5, gls[0])  # subtle recessed inner top shadow

    # Flush micro-rib dividers between chevron cells
    for dx in (14, 24, 33):
        c.vline(dx, 5, 10, gls[2])

    # Four Crisp Illuminated Cyan Directional Chevrons (>>>) pointing right
    for bx in (7, 16, 26, 35):
        # Soft ambient glow inside channel around chevron
        for gy, gx0, gx1 in [
            (5, bx - 1, bx + 2),
            (6, bx, bx + 3),
            (7, bx + 1, bx + 4),
            (8, bx + 1, bx + 4),
            (9, bx, bx + 3),
            (10, bx - 1, bx + 2),
        ]:
            for gx in range(gx0, gx1 + 1):
                if 5 <= gx <= 42:
                    c.px(gx, gy, gls[3])

        # Bright luminous cyan chevron arms & ice-cyan tip
        c.px(bx, 5, gls[5])
        c.px(bx + 1, 5, gls[5])

        c.px(bx + 1, 6, gls[5])
        c.px(bx + 2, 6, gls[6])

        c.px(bx + 2, 7, gls[6])
        c.px(bx + 3, 7, gls[6])
        c.px(bx + 4, 7, tea[5])

        c.px(bx + 2, 8, gls[6])
        c.px(bx + 3, 8, gls[6])
        c.px(bx + 4, 8, tea[5])

        c.px(bx + 1, 9, gls[5])
        c.px(bx + 2, 9, gls[6])

        c.px(bx, 10, gls[5])
        c.px(bx + 1, 10, gls[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w01-cor-bulkhd", 3, 3, "Class A", make_cor_bulkhd),
    ("sf-w01-cor-eva-rk", 3, 3, "Class A", make_cor_eva_rk),
    ("sf-w01-cor-bench", 3, 2, "Class A", make_cor_bench),
    ("sf-w01-cor-kiosk", 2, 3, "Class A", make_cor_kiosk),
    ("sf-w01-cor-trash", 1, 2, "Class A", make_cor_trash),
    ("sf-w01-cor-window", 3, 2, "Class A (hang)", make_cor_window),
    ("sf-w01-cor-pillar", 2, 3, "Class A", make_cor_pillar),
    ("sf-w01-cor-sign", 3, 1, "Class A (hang)", make_cor_sign),
    ("sf-w01-cor-exting", 1, 2, "Class A (hang)", make_cor_exting),
    ("sf-w01-cor-guide-dc", 3, 1, "Class C (decal)", make_cor_guide_dc),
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
        "SF01 Bridge, Medbay & Lab - Batch sf01_b10 Corridor, Airlock, Bulkhead & Signs (4x QA + 1x | hunter-gate.json)",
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

        short_id = item_id.replace("sf-w01-", "")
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
