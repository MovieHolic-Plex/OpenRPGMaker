#!/usr/bin/env python3
"""1-Pass 3/4 pixel-art generator for SF02 batch sf02_b07.

Slug: sf02_hangar_cargo_outpost / Batch: sf02_b07
Title: 우주 정거장 세관·보안 검색대·감옥 구치소 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (25-45% top plane + front elevation, top-left light)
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def chamfer_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
        cut: int = 2,
    ) -> None:
        """Draw an octagonal/chamfered filled shape with material-colored outline."""
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            inset = max(0, cut - dy)
            lx = x0 + inset
            rx = x1 - inset
            for x in range(lx, rx + 1):
                is_edge = (
                    y == y0
                    or y == y1
                    or x == lx
                    or x == rx
                )
                self.px(x, y, outline if is_edge else fill)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w02-sec-gate (3x3 = 48x48, Class A)
# 우주 항구 승객 생체 보안 검색 아치
# Sleek white-and-cyan full-body sci-fi security scanner portal with status bar.
# ---------------------------------------------------------------------------
def make_sec_gate() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    kur = R["kuro"]
    asp = R["asphalt"]
    ora = R["orange"]

    # Walk-through stepped base platform (y=34..45, x=3..44) + soft bottom-right shadow
    c.chamfer_box(5, 37, 45, 46, asp[0], kur[0], cut=3)
    c.chamfer_box(3, 35, 44, 45, stl[3], stl[1], cut=3)
    # 3/4 top deck of base platform (y=36..42)
    c.rect(5, 36, 42, 42, stl[4])
    c.hline(6, 41, 36, stl[5])
    # Center recessed dark anti-slip walkway mat (x=14..33, y=35..44)
    c.rect(14, 35, 33, 44, kur[2])
    c.rect(15, 36, 32, 42, kur[1])
    # Cyan floor scan alignment guide lines across walkway mat
    c.hline(16, 31, 37, gls[3])
    c.hline(16, 31, 41, gls[4])
    for gx in (18, 23, 24, 29):
        c.vline(gx, 38, 40, tea[3])
    # Sloped front entry threshold ramp (y=43..44) with subtle hazard ticks
    c.hline(6, 41, 43, stl[5])
    c.hline(6, 41, 44, stl[2])
    for hx in (16, 20, 27, 31):
        c.px(hx, 43, ora[4])
        c.px(hx + 1, 43, ora[3])

    # Twin sculpted side pillars (left x=4..15, right x=32..43, y=13..42)
    for side, (px0, px1) in enumerate([(4, 15), (32, 43)]):
        # Outer chamfered ceramic-white armor shell
        c.chamfer_box(px0, 13, px1, 42, wht[4], cwh[0], cut=2)
        # Top-left daylight shading across pillar front face
        if side == 0:
            c.rect(px0 + 1, 14, px0 + 4, 40, wht[5])
            c.vline(px0 + 1, 15, 39, wht[6])
            c.rect(px1 - 3, 15, px1 - 1, 40, cwh[3])
            # Inner vertical cyan biometric scanner emitter strip (facing center passage)
            c.rect(px1 - 2, 16, px1, 37, gls[1])
            c.vline(px1 - 1, 17, 36, gls[5])
            c.vline(px1, 18, 35, gls[6])
            for sy in range(19, 36, 4):
                c.px(px1 - 1, sy, wht[6])
        else:
            c.rect(px0 + 1, 15, px0 + 3, 40, wht[5])
            c.rect(px1 - 4, 15, px1 - 1, 40, cwh[2])
            # Inner vertical cyan biometric scanner emitter strip (facing center passage)
            c.rect(px0, 16, px0 + 2, 37, gls[1])
            c.vline(px0 + 1, 17, 36, gls[5])
            c.vline(px0, 18, 35, gls[6])
            for sy in range(19, 36, 4):
                c.px(px0 + 1, sy, wht[6])

        # Horizontal panel joints & armored knee bumper (y=33..38)
        c.hline(px0 + 1, px1 - 1, 21, cwh[1])
        c.hline(px0 + 1, px1 - 1, 32, cwh[1])
        c.rect(px0 + 1, 33, px1 - 1, 38, stl[3])
        c.hline(px0 + 2, px1 - 2, 33, stl[5])
        c.hline(px0 + 2, px1 - 2, 38, stl[1])
        # Bolted titanium floor flange (y=39..41)
        c.rect(px0 + 1, 39, px1 - 1, 41, stl[2])
        c.px(px0 + 2, 40, stl[5])
        c.px(px1 - 2, 40, stl[5])

    # Front-facing biometric telemetry sub-screens on left & right pillars (y=23..30)
    # Left pillar: live cyan body-scan waveform screen
    c.rect(6, 23, 11, 30, gls[0])
    c.frame(6, 23, 11, 30, til[2])
    c.px(8, 25, gls[5])
    c.px(9, 25, gls[6])
    c.vline(8, 26, 28, tea[4])
    c.vline(9, 26, 28, gls[5])
    c.px(7, 27, gls[4])
    c.px(10, 27, gls[4])
    # Right pillar: clearance pass reader + glowing green LED
    c.rect(36, 23, 41, 30, kur[1])
    c.frame(36, 23, 41, 30, til[2])
    c.rect(37, 24, 40, 26, grn[4])
    c.px(38, 24, grn[5])
    c.hline(37, 40, 28, gls[5])
    c.px(38, 29, tea[4])

    # Subtle intermittent horizontal laser scan nodes inside upper archway corners
    c.hline(16, 18, 17, gls[4])
    c.hline(29, 31, 17, gls[4])
    c.px(16, 25, gls[5])
    c.px(31, 25, gls[5])

    # Overhead 3/4 scanner bridge canopy (y=2..16, x=3..44 -> 11px deep top plane!)
    # Sculpted outer wings + top plane
    c.chamfer_box(3, 2, 44, 16, wht[4], cwh[0], cut=3)
    # Sunlit 3/4 top roof surface (y=3..11)
    c.chamfer_box(4, 3, 43, 11, wht[5], cwh[2], cut=2)
    c.hline(7, 40, 3, wht[6])
    c.hline(6, 36, 4, wht[6])
    c.vline(5, 5, 9, wht[6])
    # Roof expansion seams & twin glowing cyan shoulder fins on roof
    c.vline(15, 3, 10, cwh[2])
    c.vline(32, 3, 10, cwh[2])
    c.rect(7, 5, 12, 8, gls[2])
    c.rect(8, 6, 11, 7, gls[5])
    c.px(8, 6, wht[6])
    c.rect(35, 5, 40, 8, gls[2])
    c.rect(36, 6, 39, 7, gls[5])
    c.px(36, 6, wht[6])

    # Central roof recessed titanium millimeter-wave radar dome (x=18..29, y=4..9)
    c.chamfer_box(18, 4, 29, 9, stl[3], stl[1], cut=1)
    c.rect(20, 5, 27, 7, stl[5])
    c.hline(21, 25, 5, wht[6])
    c.hline(21, 26, 8, gls[5])

    # Front overhang bevel & recessed status bar fascia (y=11..16)
    c.hline(5, 42, 11, wht[6])  # crisp front roof edge highlight
    c.rect(5, 12, 42, 15, cwh[2])
    # Wide dark-glass status bar across bridge front (x=10..37, y=12..15)
    c.rect(10, 12, 37, 15, gls[0])
    c.hline(10, 37, 12, til[1])
    # Crisp glowing cyan & green status bar segments
    c.rect(12, 13, 16, 14, grn[4])
    c.px(12, 13, grn[5])
    c.rect(18, 13, 29, 14, gls[5])
    c.hline(19, 28, 13, gls[6])
    c.px(23, 13, wht[6])
    c.px(24, 13, wht[6])
    c.rect(31, 13, 35, 14, tea[4])
    c.px(31, 13, tea[5])
    # Under-arch soffit shadow
    c.hline(15, 32, 16, til[1])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w02-sec-desk (3x2 = 48x32, Class A)
# 항구 출입국 심사 관제 부스
# Armored glass-fronted customs checkpoint desk with holographic passport scanner.
# ---------------------------------------------------------------------------
def make_sec_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    ora = R["orange"]
    grn = R["green"]
    red = R["red"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.chamfer_box(4, 24, 46, 30, asp[0], kur[0], cut=3)

    # Upper ballistic glass shield & titanium header frame (x=5..42, y=1..13)
    # Top header beam (3/4 top plane y=1..4)
    c.chamfer_box(5, 1, 42, 5, stl[4], stl[1], cut=2)
    c.hline(7, 40, 2, wht[5])
    c.hline(7, 40, 3, stl[6])
    # Status strip in center of top header
    c.hline(19, 28, 3, gls[5])
    c.px(17, 3, grn[4])
    c.px(30, 3, ora[4])

    # Left, center-mullion, and right steel frame posts for ballistic glass (y=5..13)
    c.rect(5, 5, 7, 13, stl[3])
    c.vline(5, 5, 13, stl[1])
    c.vline(6, 5, 12, stl[5])
    c.rect(40, 5, 42, 13, stl[2])
    c.vline(42, 5, 13, stl[0])
    c.vline(40, 5, 12, stl[4])

    # Tinted armored glass panes (x=8..39, y=5..12)
    c.rect(8, 5, 39, 12, gls[2])
    c.hline(8, 39, 5, gls[1])
    # Subtle officer console silhouette & blue glow visible behind tinted glass
    c.rect(11, 7, 18, 11, gls[1])
    c.hline(12, 17, 8, blu[4])
    # Crisp diagonal specular glass reflection streaks
    for d in range(6):
        c.px(10 + d, 6 + min(d, 5), gls[5])
        c.px(11 + d, 6 + min(d, 5), gls[6])
        c.px(31 + d, 6 + min(d, 5), gls[4])
        c.px(32 + d, 6 + min(d, 5), gls[5])
    # Vertical glass panel seam ticks
    c.vline(18, 5, 12, gls[3])
    c.vline(29, 5, 12, gls[3])

    # Circular brushed-steel speak-thru voice grille in center glass (x=21..26, y=6..10)
    c.chamfer_box(21, 6, 26, 10, stl[4], stl[1], cut=1)
    c.px(23, 7, kur[1])
    c.px(24, 7, kur[1])
    c.px(23, 9, kur[1])
    c.px(24, 9, kur[1])
    c.px(22, 8, stl[6])

    # Recessed document / passport pass-through slot under glass (x=19..28, y=12..13)
    c.rect(19, 12, 28, 13, kur[0])
    c.hline(20, 27, 13, stl[3])

    # Wide wrap-around 3/4 countertop deck (y=12..18, x=2..45)
    c.chamfer_box(2, 12, 45, 18, wht[4], cwh[0], cut=3)
    c.rect(4, 13, 43, 16, wht[5])
    c.hline(5, 42, 13, wht[6])
    c.hline(4, 43, 17, wht[6])  # sunlit front counter lip

    # Left counter wing equipment: officer angled biometric terminal & gate toggle buttons (x=6..15, y=11..16)
    c.rect(7, 11, 14, 15, kur[2])
    c.frame(7, 11, 14, 15, stl[1])
    c.hline(8, 13, 12, stl[5])
    c.px(9, 14, grn[4])
    c.px(11, 14, red[4])
    c.px(13, 14, gls[5])

    # Right counter wing: Holographic Passport Scanner + floating glowing ID hologram! (x=30..41)
    # Scanner optical pad on counter (x=30..40, y=13..16)
    c.rect(30, 13, 40, 16, stl[1])
    c.rect(31, 14, 39, 15, gls[5])
    c.hline(32, 38, 14, wht[6])
    # Floating holographic passport projection above pad (x=31..39, y=7..13)
    c.frame(31, 8, 39, 12, tea[4])
    c.rect(32, 9, 38, 11, gls[4])
    c.rect(32, 9, 33, 11, ora[4])  # holo photo/emblem chip in amber
    c.px(32, 9, ora[5])
    c.hline(35, 38, 9, wht[6])     # holo passport data lines
    c.hline(35, 37, 11, tea[5])
    c.px(33, 13, tea[5])           # projection emitter ray
    c.px(37, 13, tea[5])

    # Armored 3-facet front elevation apron (y=18..29, x=3..44)
    c.chamfer_box(3, 18, 44, 29, til[3], til[0], cut=2)
    # Under-counter cyan accent LED strip (y=18)
    c.hline(5, 42, 18, gls[2])
    c.hline(12, 35, 18, gls[5])
    c.hline(18, 29, 18, gls[6])

    # Left angled wing armor panel (x=4..12, y=19..27)
    c.rect(4, 19, 12, 27, cwh[3])
    c.vline(4, 19, 27, cwh[4])
    c.vline(12, 19, 27, til[1])
    c.rect(6, 21, 10, 25, til[3])

    # Right angled wing armor panel (x=35..43, y=19..27)
    c.rect(35, 19, 43, 27, cwh[1])
    c.vline(35, 19, 27, til[1])
    c.rect(37, 21, 41, 25, til[2])

    # Proud center blast armor shield (x=13..34, y=19..27)
    c.rect(13, 19, 34, 27, wht[4])
    c.hline(14, 33, 19, wht[5])
    c.vline(13, 19, 27, wht[5])
    c.vline(34, 19, 27, cwh[1])
    # Embossed blue-and-platinum Customs Authority chevron emblem in center (x=20..27, y=20..26)
    c.chamfer_box(20, 20, 27, 26, blu[2], til[1], cut=1)
    c.hline(21, 26, 21, blu[4])
    c.hline(22, 25, 23, wht[6])
    c.px(23, 24, ora[4])
    c.px(24, 24, ora[5])

    # Heavy dark-titanium kickplate & floor anchor bolts (y=27..29)
    c.rect(5, 27, 42, 28, stl[1])
    for bx in (8, 15, 32, 39):
        c.px(bx, 27, stl[4])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w02-sec-cell (4x3 = 64x48, Class A)
# 구치소 에너지 역장 차단 감방 벽
# Heavy steel brig doorway frame sealed by shimmering vertical cyan energy forcefield bars.
# ---------------------------------------------------------------------------
def make_sec_cell() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    pav = R["pavement"]
    wht = R["white"]
    gls = R["glass"]
    tea = R["teal"]
    ora = R["orange"]
    red = R["red"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow under left/right bastions and forcefield threshold sill
    c.rect(3, 44, 17, 46, asp[0])
    c.rect(47, 44, 62, 46, asp[0])
    c.rect(17, 45, 47, 46, kur[0])

    # Overhead reinforced bulkhead top slab (3/4 top plane: y=2..13, x=2..61)
    # Center lintel roof (x=14..49, y=3..12) + prouder projecting end-bastion roofs (x=2..15, x=48..61, y=2..13)
    c.chamfer_box(13, 3, 50, 13, stl[4], stl[0], cut=1)
    c.rect(14, 4, 49, 11, stl[4])
    c.hline(14, 49, 4, stl[5])
    c.hline(14, 49, 12, stl[6])
    # Glowing cyan high-voltage bus conduit recessed across top lintel roof (y=7..8)
    c.rect(15, 7, 48, 8, stl[1])
    c.hline(16, 47, 7, gls[4])
    c.hline(18, 45, 8, gls[5])
    for nx in range(19, 46, 6):
        c.px(nx, 7, wht[6])

    # Left & Right projecting armored bastion top caps (y=2..13)
    for bx0, bx1 in [(2, 15), (48, 61)]:
        c.chamfer_box(bx0, 2, bx1, 13, stl[4], stl[0], cut=2)
        c.rect(bx0 + 2, 3, bx1 - 2, 11, stl[5])
        c.hline(bx0 + 3, bx1 - 3, 3, stl[6])
        c.hline(bx0 + 2, bx1 - 2, 12, wht[5])
        # Recessed armored roof vent grate on each bastion top
        c.rect(bx0 + 4, 5, bx1 - 4, 9, stl[2])
        for vy in (6, 8):
            c.hline(bx0 + 5, bx1 - 5, vy, kur[1])

    # Center recessed doorway lintel & bottom emitter threshold sill (x=15..48)
    # Upper emitter bar (y=13..17)
    c.rect(15, 13, 48, 17, stl[2])
    c.hline(15, 48, 13, stl[1])
    c.hline(16, 47, 15, kur[1])
    c.hline(15, 48, 17, stl[0])
    # Lower 3/4 threshold sill plate (y=40..45)
    c.rect(15, 40, 48, 45, stl[2])
    c.hline(16, 47, 40, stl[1])
    c.rect(16, 41, 47, 43, stl[4])
    c.hline(16, 47, 41, stl[5])
    c.hline(15, 48, 45, stl[0])

    # Shimmering vertical cyan energy forcefield bars (7 bars across x=16..47, y=18..39)
    # Transparent space between bars so prison cell interior / floor shows cleanly through!
    bar_xs = [18, 22, 26, 31, 36, 40, 44]
    for idx, bx in enumerate(bar_xs):
        # Upper & lower emitter sockets
        c.rect(bx - 1, 15, bx + 1, 17, gls[3])
        c.px(bx, 16, wht[6])
        c.rect(bx - 1, 40, bx + 1, 42, gls[3])
        c.px(bx, 41, wht[6])

        # Vertical plasma/forcefield bar (3px wide: aura-core-aura)
        c.vline(bx - 1, 18, 39, gls[3])
        c.vline(bx, 18, 39, gls[6])
        c.vline(bx + 1, 18, 39, tea[3])
        # Shimmering bright white-cyan nodes & harmonic pulses along the core
        for py in range(19 + (idx % 2) * 2, 39, 4):
            c.px(bx, py, wht[6])
            c.px(bx - 1, py, gls[5])
            c.px(bx + 1, py, tea[4])

    # Horizontal energy containment harmonic arcs at y=23 and y=34 linking the bars
    for hy in (23, 34):
        for x in range(17, 47):
            if c.buf[hy, x, 3] == 0:
                c.px(x, hy, gls[4] if (x % 2 == 0) else tea[3])

    # Inner doorway armored jamb columns (x=15..16 and x=47..48, y=14..44)
    c.rect(15, 14, 16, 44, stl[1])
    c.vline(16, 15, 43, gls[2])
    c.rect(47, 14, 48, 44, stl[1])
    c.vline(47, 15, 43, gls[2])

    # Left & Right heavy armored bulkhead bastions front elevation (y=14..45)
    for side, (bx0, bx1) in enumerate([(2, 15), (48, 61)]):
        c.chamfer_box(bx0, 13, bx1, 45, ibu[3], stl[0], cut=1)
        # Layered blast plate bevels (top-left lit)
        c.rect(bx0 + 1, 14, bx1 - 1, 38, ibu[4] if side == 0 else ibu[3])
        c.vline(bx0 + 1, 14, 38, stl[5] if side == 0 else stl[4])
        c.vline(bx1 - 1, 14, 38, stl[1])
        c.hline(bx0 + 1, bx1 - 1, 14, stl[5])
        c.hline(bx0 + 1, bx1 - 1, 27, stl[1])
        c.hline(bx0 + 1, bx1 - 1, 28, stl[4])

        # Lower hazard-striped armored bumper plinth (y=39..44)
        c.rect(bx0 + 1, 39, bx1 - 1, 44, kur[2])
        c.hline(bx0 + 1, bx1 - 1, 39, stl[4])
        for hx in range(bx0 + 2, bx1 - 1):
            stripe = ((hx + 1) // 2) % 2 == 0
            col = ora[4] if stripe else kur[1]
            c.px(hx, 41, col)
            c.px(hx, 42, ora[3] if stripe else kur[1])

    # Left bastion detail: Cell block stencil plate ("C-4" / bar glyph) + armored power conduit (x=4..13, y=16..36)
    c.rect(4, 17, 12, 23, til[1])
    c.frame(4, 17, 12, 23, stl[4])
    # Crisp pixel "04" cell number
    c.rect(6, 19, 7, 21, wht[5])
    c.px(10, 19, ora[4])
    c.px(9, 20, ora[4])
    c.hline(9, 10, 20, ora[5])
    c.vline(10, 19, 21, ora[5])
    # Heavy vertical power conduit & rivets
    c.vline(6, 29, 37, stl[2])
    c.vline(7, 29, 37, stl[5])
    c.rect(9, 31, 12, 35, til[2])
    c.px(10, 33, gls[5])

    # Right bastion detail: Biometric Brig Forcefield Lock Control Panel (x=50..59, y=17..35)
    c.rect(50, 17, 59, 35, kur[1])
    c.frame(50, 17, 59, 35, stl[2])
    # Amber lock status screen (y=19..24)
    c.rect(52, 19, 57, 24, ora[0])
    c.rect(53, 21, 56, 23, ora[4])
    c.hline(54, 55, 20, ora[5])  # padlock shackle
    c.px(54, 22, wht[6])
    # Glowing cyan biometric palm pad & red lockdown button (y=26..33)
    c.rect(52, 26, 55, 30, gls[2])
    c.rect(53, 27, 54, 29, gls[5])
    c.px(57, 27, red[4])
    c.px(57, 29, ora[4])
    c.hline(52, 57, 32, stl[4])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w02-sec-cctv (3x2 = 48x32, Class A)
# 보안실 다중 감시 모니터 관제 콘솔
# Dark security station desk with six tiled blue-lit surveillance camera screens.
# ---------------------------------------------------------------------------
def make_sec_cctv() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    kur = R["kuro"]
    til = R["tile"]
    blu = R["blue"]
    gls = R["glass"]
    tea = R["teal"]
    wht = R["white"]
    ora = R["orange"]
    red = R["red"]
    grn = R["green"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.chamfer_box(4, 24, 46, 30, asp[0], kur[0], cut=3)

    # Sculpted twin dark-titanium support pedestals + recessed server knee-well (y=21..29)
    # Left pedestal (x=3..14), Right pedestal (x=33..44), Center recessed rack (x=15..32)
    c.rect(14, 21, 33, 28, kur[1])
    c.hline(15, 32, 22, gls[4])  # under-desk cyan ambient light bar
    # Server telemetry rack blades inside center bay
    for ry in (24, 26):
        c.hline(17, 30, ry, kur[3])
        c.px(18, ry, blu[4])
        c.px(20, ry, grn[4])
        c.px(28, ry, ora[4])

    for side, (px0, px1) in enumerate([(3, 14), (33, 44)]):
        c.chamfer_box(px0, 21, px1, 29, kur[3], kur[0], cut=2)
        c.hline(px0 + 1, px1 - 1, 22, stl[4] if side == 0 else stl[3])
        c.rect(px0 + 2, 24, px1 - 2, 27, stl[2])
        c.px(px0 + 3, 25, gls[5])

    # Wide wrap-around 3/4 operator control deck (y=15..22, x=2..45)
    c.chamfer_box(2, 15, 45, 22, kur[4], kur[1], cut=3)
    c.rect(4, 16, 43, 20, stl[3])
    c.hline(5, 42, 16, stl[4])
    c.hline(5, 42, 21, stl[5])  # sunlit front wrist-rest bevel

    # Operator desk controls:
    # Left wing (x=6..13): gooseneck comms mic + alarm keyswitches
    c.rect(6, 17, 12, 19, kur[2])
    c.px(7, 18, red[4])
    c.px(9, 18, ora[4])
    c.px(11, 18, grn[4])
    c.vline(8, 14, 16, stl[5])
    c.px(9, 14, stl[6])
    # Center matrix (x=15..32): backlit camera switcher keyboard & jog shuttle
    c.rect(15, 17, 32, 20, kur[1])
    for kx in range(16, 28, 2):
        c.px(kx, 18, blu[4])
        c.px(kx, 19, gls[5] if (kx % 4 == 0) else stl[4])
    c.rect(29, 18, 31, 19, tea[4])
    # Right wing (x=34..41): PTZ camera joystick & glowing cyan trackball
    c.rect(34, 17, 41, 20, kur[2])
    c.rect(35, 18, 36, 19, gls[5])
    c.px(35, 18, wht[6])
    c.vline(39, 15, 18, stl[5])
    c.px(39, 15, ora[4])

    # Upper angled 6-screen surveillance monitor array housing (x=5..42, y=1..16)
    # 3/4 Top monitor hood & cooling vents (y=1..4)
    c.chamfer_box(5, 1, 42, 16, kur[2], kur[0], cut=2)
    c.chamfer_box(6, 1, 41, 5, stl[4], kur[1], cut=2)
    c.hline(8, 39, 2, stl[5])
    c.hline(8, 39, 4, stl[6])
    # Cooling vent ticks & red live-recording tally beacon on top hood
    for vx in (11, 13, 15, 32, 34, 36):
        c.px(vx, 3, kur[2])
    c.rect(22, 2, 25, 3, red[3])
    c.px(23, 2, red[5])

    # 6 Tiled Blue-Lit Surveillance Camera Screens (3 cols x 2 rows, y=5..15)
    col_ranges = [(7, 17), (19, 28), (30, 40)]
    row_ranges = [(5, 9), (11, 15)]

    for r_idx, (sy0, sy1) in enumerate(row_ranges):
        for c_idx, (sx0, sx1) in enumerate(col_ranges):
            idx = r_idx * 3 + c_idx
            # Deep blue monitor backlight base
            c.rect(sx0, sy0, sx1, sy1, blu[1])
            c.hline(sx0, sx1, sy0, blu[2])
            c.hline(sx0 + 1, sx1 - 1, sy1, gls[3])

            if idx == 0:
                # Cam 1: Corridor perspective walls + walking cyan blip
                c.px(sx0 + 1, sy0 + 1, blu[4])
                c.px(sx1 - 1, sy0 + 1, blu[4])
                c.hline(sx0 + 3, sx1 - 3, sy0 + 2, gls[4])
                c.vline(sx0 + 5, sy0 + 2, sy0 + 3, gls[6])
                c.px(sx0 + 5, sy0 + 1, wht[6])
            elif idx == 1:
                # Cam 2: Hangar shuttle silhouette & docking grid
                c.hline(sx0 + 2, sx1 - 2, sy0 + 3, blu[3])
                c.rect(sx0 + 3, sy0 + 1, sx0 + 6, sy0 + 2, gls[5])
                c.px(sx0 + 4, sy0 + 1, wht[6])
                c.px(sx1 - 2, sy0 + 1, grn[4])
            elif idx == 2:
                # Cam 3: Brig forcefield vertical cyan bars + amber prisoner alert dot
                for bx in range(sx0 + 2, sx1 - 1, 2):
                    c.vline(bx, sy0 + 1, sy1 - 1, gls[5])
                c.px(sx0 + 5, sy0 + 2, ora[5])
                c.px(sx1 - 1, sy0 + 1, red[4])
            elif idx == 3:
                # Cam 4: Circular airlock blast door schematic
                c.frame(sx0 + 3, sy0 + 1, sx0 + 7, sy0 + 3, gls[5])
                c.px(sx0 + 5, sy0 + 2, tea[5])
                c.px(sx0 + 1, sy0 + 1, gls[6])
            elif idx == 4:
                # Cam 5: Cargo container stacks & scanner sweep line
                c.rect(sx0 + 1, sy0 + 2, sx0 + 3, sy0 + 3, blu[4])
                c.rect(sx0 + 5, sy0 + 1, sx0 + 7, sy0 + 3, gls[4])
                c.hline(sx0 + 1, sx1 - 1, sy0 + 2, tea[5])
            else:
                # Cam 6: Live biometric/perimeter radar waveform
                for wx, wy in [(1, 3), (2, 2), (3, 3), (4, 1), (5, 2), (6, 3), (7, 2), (8, 2)]:
                    c.px(sx0 + wx, sy0 + wy, tea[4] if wx % 2 else gls[6])
                c.px(sx1 - 1, sy0 + 1, ora[4])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w02-sec-stasis (2x3 = 32x48, Class A)
# 위험 죄수 정지장 격리 캡슐
# Reinforced hexagonal containment pod glowing amber with magnetic lock clamps.
# ---------------------------------------------------------------------------
def make_sec_stasis() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    ora = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    gls = R["glass"]
    red = R["red"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Hexagonal ground contact shadow (bottom-right)
    c.chamfer_box(5, 39, 30, 47, asp[0], kur[0], cut=4)

    # Heavy hexagonal base pedestal (y=35..45, x=3..28)
    c.chamfer_box(3, 35, 28, 45, stl[3], stl[0], cut=4)
    # 3/4 top bevel ring of base pedestal (y=35..38)
    c.hline(7, 24, 36, stl[5])
    c.hline(6, 25, 37, stl[4])
    # Front hazard warning chevron band on pedestal (y=41..43)
    for hx in range(6, 26):
        stripe = ((hx + 1) // 2) % 2 == 0
        c.px(hx, 42, ora[4] if stripe else kur[1])
        c.px(hx, 43, ora[3] if stripe else kur[1])
    # Front stasis diagnostic readout micro-panel (x=11..20, y=38..40)
    c.rect(11, 38, 20, 40, kur[1])
    c.hline(12, 16, 39, gls[5])
    c.px(18, 39, ora[5])
    c.px(19, 39, red[4])

    # Main vertical hexagonal containment body (x=5..26, y=12..36)
    c.chamfer_box(5, 12, 26, 36, stl[2], stl[0], cut=2)
    # Left & right heavy vertical titanium structural ribs
    c.rect(5, 13, 8, 35, stl[4])
    c.vline(6, 13, 35, stl[5])
    c.vline(5, 14, 34, stl[1])
    c.rect(23, 13, 26, 35, stl[2])
    c.vline(25, 14, 34, stl[1])

    # Glowing Amber Hexagonal Stasis Viewport (x=9..22, y=13..34)
    c.chamfer_box(9, 13, 22, 34, ora[3], ora[0], cut=2)
    # Cylindrical luminous amber stasis field gradient (left-center hot golden core -> deep amber edges)
    for y in range(14, 34):
        c.px(10, y, ora[2])
        c.px(11, y, ora[3])
        c.px(12, y, ora[4])
        c.px(13, y, ora[5])
        c.px(14, y, aka[7])
        c.px(15, y, ora[5])
        c.px(16, y, ora[4])
        c.px(17, y, ora[4])
        c.px(18, y, ora[3])
        c.px(19, y, ora[2])
        c.px(20, y, ora[2])
        c.px(21, y, ora[1])

    # Suspended prisoner stasis silhouette / neural restraint silhouette inside amber field (x=13..18, y=16..31)
    c.rect(14, 16, 17, 18, ora[1])  # head/visor silhouette in stasis
    c.hline(15, 16, 17, gls[5])     # glowing stasis neural inhibitor visor!
    c.rect(13, 19, 18, 25, ora[1])  # torso silhouette
    c.vline(14, 26, 30, ora[1])     # left leg silhouette
    c.vline(17, 26, 30, ora[1])     # right leg silhouette
    # Specular glass reflection streak over top-left of amber viewport
    c.vline(11, 15, 21, wht[6])
    c.px(12, 15, aka[7])
    # Floating stasis energy bubbles/particles
    c.px(12, 28, wht[6])
    c.px(19, 18, ora[5])
    c.px(18, 29, aka[7])

    # 4 Protruding Heavy Magnetic Lock Clamps on left & right sides (x=2..8 & x=23..29, y=16..20 & y=27..31)
    # Plus central horizontal magnetic lock band across viewport at y=23..24!
    c.rect(7, 23, 24, 24, stl[2])
    c.hline(7, 24, 23, stl[5])
    c.rect(13, 22, 18, 25, stl[3])
    c.frame(13, 22, 18, 25, stl[0])
    c.rect(15, 23, 16, 24, ora[5])  # central magnetic lock amber core

    for cy0 in (16, 27):
        # Left magnetic clamp jaw (x=2..7)
        c.rect(2, cy0, 7, cy0 + 4, stl[1])
        c.rect(3, cy0 + 1, 7, cy0 + 3, stl[4])
        c.hline(3, 6, cy0 + 1, stl[6])
        c.px(4, cy0 + 2, ora[5])
        # Right magnetic clamp jaw (x=24..29)
        c.rect(24, cy0, 29, cy0 + 4, stl[0])
        c.rect(24, cy0 + 1, 28, cy0 + 3, stl[3])
        c.hline(25, 28, cy0 + 1, stl[4])
        c.px(27, cy0 + 2, ora[4])

    # Sculpted 3/4 Hexagonal Armored Top Crown (y=1..13, x=4..27 -> 13px tall ~ 28% height!)
    c.chamfer_box(4, 2, 27, 13, stl[4], stl[0], cut=4)
    c.chamfer_box(6, 3, 25, 11, stl[5], stl[2], cut=3)
    c.hline(9, 21, 3, wht[5])
    c.hline(8, 20, 4, stl[6])
    c.hline(7, 24, 12, wht[5])  # crisp front crown rim
    # Central circular stasis field generator hub on top plane (x=11..20, y=4..9)
    c.chamfer_box(11, 4, 20, 9, kur[2], stl[1], cut=2)
    c.rect(13, 5, 18, 8, ora[3])
    c.rect(14, 6, 17, 7, ora[5])
    c.px(14, 6, wht[6])
    # Side cryo-umbilical couplers on crown
    c.rect(7, 6, 9, 8, ibu[3])
    c.rect(22, 6, 24, 8, ibu[2])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w02-sec-turret (1x2 = 16x32, Class A, hang=True)
# 천장·기둥형 보안 자동 스캔 카메라
# Sleek armored turret camera housing with glowing crimson optical lens.
# ---------------------------------------------------------------------------
def make_sec_turret() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    red = R["red"]
    pnk = R["pink"]
    ora = R["orange"]
    ink = R["ink"]

    # Tight wall/pillar mounting contact shadow behind upper bracket ONLY (no ground shadow for hang=True)
    c.vline(13, 3, 10, ink[0])
    c.hline(4, 13, 10, ink[0])

    # Upper octagonal titanium wall/ceiling anchor bracket (x=2..12, y=1..9)
    c.chamfer_box(2, 1, 12, 9, stl[3], stl[0], cut=2)
    # Visible 3/4 top flange bevel (y=2..4)
    c.hline(4, 10, 2, wht[5])
    c.hline(3, 11, 3, stl[5])
    c.rect(4, 4, 10, 7, stl[4])
    # 4 corner mounting bolts
    for bx, by in [(4, 4), (10, 4), (4, 7), (10, 7)]:
        c.px(bx, by, stl[1])

    # Articulated servo gimbal neck & side telemetry cable (y=8..13)
    c.rect(5, 8, 9, 13, kur[2])
    c.vline(5, 8, 12, stl[4])
    c.vline(9, 8, 12, kur[0])
    c.hline(6, 8, 10, stl[3])
    # Coiled armored power cable loop on right side of neck
    c.px(11, 8, kur[1])
    c.vline(12, 9, 12, kur[1])
    c.px(11, 13, kur[2])

    # Sleek armored turret pod housing (x=2..13, y=12..28)
    # Outer chamfered white-and-titanium shell
    c.chamfer_box(2, 12, 13, 28, wht[4], cwh[0], cut=3)
    # 3/4 sunlit upper tactical brow cowl (y=13..17)
    c.hline(5, 10, 13, wht[6])
    c.hline(4, 11, 14, wht[6])
    c.rect(3, 15, 12, 17, wht[5])
    c.hline(4, 11, 17, cwh[3])
    # Side ear armor pods (x=1..2 and x=13..14, y=18..23)
    c.rect(1, 18, 2, 23, stl[4])
    c.vline(1, 19, 22, stl[1])
    c.rect(13, 18, 14, 23, stl[2])
    c.vline(14, 19, 22, stl[0])

    # Recessed dark optical visor cavity (x=4..11, y=18..25)
    c.chamfer_box(4, 18, 11, 25, kur[1], kur[0], cut=1)

    # Glowing Crimson Optical Lens in center (x=5..10, y=19..24)
    c.chamfer_box(5, 19, 10, 24, red[2], red[0], cut=1)
    c.rect(6, 20, 9, 23, red[3])
    c.rect(7, 21, 8, 22, red[4])
    c.px(6, 20, pnk[5])  # crisp top-left hot specular lens glint!
    c.px(7, 20, red[5])
    c.px(8, 22, red[5])

    # Secondary micro IR laser rangefinder LED & lower chin stabilizer fin (y=26..29)
    c.px(4, 24, ora[4])
    c.rect(5, 27, 10, 29, stl[2])
    c.hline(6, 9, 27, stl[4])
    c.hline(6, 9, 29, stl[0])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w02-sec-bollard (3x1 = 48x16, Class A)
# 항구 통제구역 자동 승강 볼라드
# Row of thick titanium retractable security posts with glowing amber warning rings.
# ---------------------------------------------------------------------------
def make_sec_bollard() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    stl = R["steel"]
    wht = R["white"]
    ora = R["orange"]
    aka = R["aka"]
    pav = R["pavement"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Flush recessed floor conduit bar connecting the 3 retractable bollard sockets (y=11..14, x=3..44)
    c.rect(4, 11, 44, 14, pav[1])
    c.hline(5, 43, 11, pav[3])
    c.hline(5, 43, 14, kur[0])

    # 3 Thick Cylindrical/Octagonal Retractable Titanium Posts centered at x=8, 24, 40
    centers = [8, 24, 40]
    for cx in centers:
        # Soft bottom-right ground shadow next to each bollard socket
        c.rect(cx - 3, 12, cx + 6, 15, asp[0])

        # Octagonal recessed deck collar socket (x=cx-5..cx+5, y=10..14)
        c.chamfer_box(cx - 5, 10, cx + 5, 14, kur[2], kur[0], cut=2)
        c.hline(cx - 3, cx + 3, 13, stl[3])

        # Thick Titanium Bollard Body (x=cx-4..cx+4 -> 9px wide, y=1..12)
        # Outer silhouette with material-colored steel dark ramp
        c.chamfer_box(cx - 4, 1, cx + 4, 12, stl[4], stl[0], cut=2)

        # 3/4 Top Domed/Chamfered Cap (y=1..5 -> ~42% of bollard height!)
        c.hline(cx - 2, cx + 2, 2, wht[5])
        c.hline(cx - 3, cx + 3, 3, stl[6])
        c.hline(cx - 3, cx + 3, 4, stl[5])
        c.px(cx - 2, 2, wht[6])
        c.px(cx - 2, 3, wht[6])
        c.px(cx, 3, stl[3])  # center recessed hydraulic cap bolt

        # Glowing 360-degree Amber Warning Ring Collar (y=5..6)
        c.hline(cx - 4, cx + 4, 5, ora[1])
        c.hline(cx - 4, cx + 4, 6, ora[1])
        # Cylindrical amber glow wrap (bright hot core on sunlit left-center)
        ring_cols = [ora[2], ora[4], ora[5], aka[7], ora[5], ora[4], ora[3], ora[2], ora[0]]
        for dx_i, col in enumerate(ring_cols):
            x = cx - 4 + dx_i
            c.px(x, 5, col)
            c.px(x, 6, ora[4] if col == aka[7] else col)
        c.px(cx - 1, 5, wht[6])

        # Cylindrical Brushed Titanium Lower Shaft (y=7..11)
        shaft_cols = [stl[1], stl[4], wht[5], stl[6], stl[5], stl[4], stl[3], stl[2], stl[0]]
        for dx_i, col in enumerate(shaft_cols):
            x = cx - 4 + dx_i
            for y in range(7, 12):
                c.px(x, y, col)
        # Dark hydraulic piston wiper seal at y=12
        c.hline(cx - 3, cx + 3, 12, kur[1])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w02-sec-locker (2x3 = 32x48, Class A)
# 보안대원 압수품 보관 강철 캐비닛
# Heavy numbered evidence lockers secured with glowing biometric keypad panels.
# ---------------------------------------------------------------------------
def make_sec_locker() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stl = R["steel"]
    til = R["tile"]
    ibu = R["ibushi"]
    wht = R["white"]
    gls = R["glass"]
    tea = R["teal"]
    ora = R["orange"]
    grn = R["green"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right)
    c.rect(4, 43, 30, 46, asp[0])
    c.hline(5, 29, 47, kur[0])

    # Heavy bolted left & right armored foot pedestals with recessed toe-kick gap (y=42..45)
    c.rect(3, 42, 9, 45, stl[2])
    c.frame(3, 42, 9, 45, stl[0])
    c.px(5, 43, stl[5])
    c.rect(22, 42, 28, 45, stl[2])
    c.frame(22, 42, 28, 45, stl[0])
    c.px(26, 43, stl[4])
    c.rect(10, 42, 21, 43, kur[1])

    # Main reinforced steel locker cabinet body (x=3..28, y=13..42)
    c.rect(3, 13, 28, 42, stl[1])
    # Ribbed side armor bumpers (x=2..3 and x=28..29 at upper/lower brackets)
    for by in (16, 25, 35):
        c.rect(2, by, 3, by + 3, stl[4])
        c.vline(2, by, by + 3, stl[1])
        c.rect(28, by, 29, by + 3, stl[2])
        c.vline(29, by, by + 3, stl[0])

    # 3/4 Top Plane of Cabinet (y=2..13, x=2..29 -> 12px deep ~ 27% height!)
    c.chamfer_box(2, 2, 29, 13, stl[4], stl[0], cut=2)
    c.rect(4, 3, 27, 11, stl[5])
    c.hline(5, 26, 3, stl[6])
    c.vline(4, 3, 11, wht[5])
    c.hline(4, 27, 12, wht[5])  # crisp front overhang lip
    c.hline(4, 27, 13, stl[1])  # 1px eave shadow under top lip
    # Center roof structural seam + top security alarm junction box & confiscated case tray
    c.vline(15, 3, 11, stl[3])
    # Left roof alarm transponder box + amber strobe (x=5..12, y=4..8)
    c.rect(5, 4, 12, 8, til[2])
    c.frame(5, 4, 12, 8, stl[1])
    c.hline(6, 11, 5, til[4])
    c.rect(9, 5, 11, 7, ora[4])
    c.px(9, 5, ora[5])
    # Right roof recessed tray rib (x=17..25, y=4..9)
    c.frame(17, 4, 25, 9, stl[3])
    c.rect(18, 5, 24, 8, til[3])
    c.hline(19, 22, 6, wht[4])

    # 2x2 Grid of 4 Numbered Evidence Vault Lockers (y=14..41)
    # Cols: Left (x=4..15), Right (x=16..27) | Rows: Upper (y=14..27), Lower (y=28..41)
    compartments = [
        (4, 14, 15, 27, 0),   # Locker 01 (secure cyan/green)
        (16, 14, 27, 27, 1),  # Locker 02 (quarantine amber alert!)
        (4, 28, 15, 41, 2),   # Locker 03 (secure cyan/green)
        (16, 28, 27, 41, 3),  # Locker 04 (secure cyan/green)
    ]

    for lx0, ly0, lx1, ly1, idx in compartments:
        # Recessed dark door seam
        c.frame(lx0, ly0, lx1, ly1, kur[1])
        # Beveled brushed-titanium vault door plate
        c.rect(lx0 + 1, ly0 + 1, lx1 - 1, ly1 - 1, til[3] if idx % 2 == 0 else stl[3])
        c.hline(lx0 + 1, lx1 - 1, ly0 + 1, stl[5])
        c.vline(lx0 + 1, ly0 + 1, ly1 - 1, stl[5])
        c.hline(lx0 + 1, lx1 - 1, ly1 - 1, stl[2])
        c.vline(lx1 - 1, ly0 + 1, ly1 - 1, stl[2])

        # Stencil number plaque at top-left of door (e.g. crisp 2-px tall ID tag)
        c.rect(lx0 + 2, ly0 + 2, lx0 + 5, ly0 + 4, til[1])
        c.px(lx0 + 3, ly0 + 3, wht[5])
        c.px(lx0 + 4, ly0 + 3, ora[4] if idx == 1 else gls[6])

        # 3 armored louver vent slots on left side of door
        for vy in (ly0 + 6, ly0 + 8, ly0 + 10):
            c.hline(lx0 + 2, lx0 + 5, vy, stl[1])
            c.hline(lx0 + 2, lx0 + 5, vy + 1, stl[4])

        # Glowing Biometric Keypad & Thumbprint Scanner Panel on right side of door (x=lx1-5..lx1-2, y=ly0+4..ly0+10)
        c.rect(lx1 - 5, ly0 + 4, lx1 - 2, ly0 + 10, kur[0])
        if idx == 1:
            # Quarantine / high-risk contraband amber lock
            c.rect(lx1 - 4, ly0 + 5, lx1 - 3, ly0 + 6, ora[5])
            c.px(lx1 - 4, ly0 + 8, ora[4])
            c.px(lx1 - 3, ly0 + 8, ora[3])
            c.px(lx1 - 4, ly0 + 9, ora[4])
        else:
            # Glowing cyan biometric pad + green lock LED
            c.rect(lx1 - 4, ly0 + 5, lx1 - 3, ly0 + 7, gls[5])
            c.px(lx1 - 4, ly0 + 5, wht[6])
            c.px(lx1 - 4, ly0 + 9, grn[4])
            c.px(lx1 - 3, ly0 + 9, tea[4])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w02-sec-sign (2x2 = 32x32, Class A)
# 출입 제한 보안 구역 홀로 경고판
# Compact floor projector displaying a crisp amber holographic restricted-area icon.
# ---------------------------------------------------------------------------
def make_sec_sign() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    wht = R["white"]
    ora = R["orange"]
    aka = R["aka"]
    cha = R["cha"]
    gls = R["glass"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Soft bottom-right ground shadow under compact floor projector plinth
    c.chamfer_box(5, 24, 29, 30, asp[0], kur[0], cut=3)

    # Compact octagonal floor projector base (x=3..28, y=21..29)
    # Side stabilizer outrigger pods (x=3..6 and x=25..28, y=23..28)
    c.rect(3, 23, 6, 28, stl[2])
    c.frame(3, 23, 6, 28, stl[0])
    c.hline(4, 5, 24, stl[5])
    c.rect(25, 23, 28, 28, stl[2])
    c.frame(25, 23, 28, 28, stl[0])
    c.hline(26, 27, 24, stl[4])

    # Main projector plinth body (x=6..25, y=21..29)
    c.chamfer_box(6, 21, 25, 29, stl[3], stl[0], cut=2)
    # 3/4 Top emitter deck (y=21..25)
    c.rect(8, 22, 23, 25, stl[5])
    c.hline(9, 22, 22, wht[5])
    # Glowing amber optical projection lens trough in center of top deck (x=10..21, y=23..24)
    c.rect(10, 23, 21, 24, ora[1])
    c.hline(11, 20, 23, ora[5])
    c.hline(12, 19, 24, aka[7])
    c.px(15, 23, wht[6])
    c.px(16, 23, wht[6])

    # Front skirt hazard stripes & power LED (y=26..28)
    for hx in range(8, 24):
        stripe = ((hx + 1) // 2) % 2 == 0
        c.px(hx, 27, ora[4] if stripe else kur[1])
    c.px(8, 26, gls[5])

    # Upward discrete emitter projection rays between lens (y=23) and floating hologram (y=19)
    for rx in (9, 13, 18, 22):
        c.px(rx, 20, ora[3])
    c.px(15, 21, ora[5])
    c.px(16, 21, ora[5])

    # Floating Crisp Amber Holographic Restricted-Area Display (x=4..27, y=2..19)
    # Hologram dark-amber scanline field backing for high readability on any floor tile
    c.chamfer_box(5, 3, 26, 18, ora[0], ora[2], cut=2)
    for sy in range(4, 18, 2):
        c.hline(6, 25, sy, ora[1])

    # Crisp floating holographic corner target brackets (bright golden amber)
    # Top-left bracket
    c.hline(4, 8, 2, ora[5])
    c.vline(4, 2, 6, ora[5])
    c.px(4, 2, wht[6])
    # Top-right bracket
    c.hline(23, 27, 2, ora[4])
    c.vline(27, 2, 6, ora[4])
    # Bottom-left bracket
    c.hline(4, 8, 19, ora[4])
    c.vline(4, 15, 19, ora[4])
    # Bottom-right bracket
    c.hline(23, 27, 19, ora[4])
    c.vline(27, 15, 19, ora[4])

    # Bold Amber Warning Triangle + Exclamation Icon in center (x=10..21, y=5..16)
    # Triangle rows from apex (y=5, x=15..16) down to base (y=15, x=10..21)
    for dy in range(11):
        y = 5 + dy
        half = dy // 2 + 1
        lx = 16 - half
        rx = 15 + half
        if dy == 10:
            c.hline(lx, rx, y, ora[5])
        else:
            c.px(lx, y, ora[5])
            c.px(rx, y, ora[4])
            if rx - lx >= 2:
                c.hline(lx + 1, rx - 1, y, ora[2] if (y % 2 == 0) else ora[3])
    c.px(15, 5, wht[6])
    c.px(16, 5, aka[7])

    # Bright white-amber exclamation mark inside warning triangle
    c.rect(15, 8, 16, 11, aka[7])
    c.px(15, 8, wht[6])
    c.px(15, 9, wht[6])
    c.rect(15, 13, 16, 13, wht[6])

    # Side holographic restricted-text micro-bars (left x=6..9, right x=22..25)
    c.hline(6, 9, 7, ora[4])
    c.hline(6, 8, 9, ora[3])
    c.hline(23, 25, 7, ora[4])
    c.hline(22, 25, 9, ora[3])
    # Bottom holo banner strip ("RESTRICTED" pixel ticks at y=17)
    for tx in (8, 9, 11, 13, 14, 16, 18, 19, 21, 23):
        c.px(tx, 17, ora[5] if tx % 3 == 0 else ora[4])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w02-sec-scan-dc (2x2 = 32x32, Class C, decal=True)
# 검색대 바닥 발자국 스캔 패드(바닥)
# Walkable glowing floor scanner plate with twin cyan footprint alignment markers.
# ---------------------------------------------------------------------------
def make_sec_scan_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    pav = R["pavement"]
    gls = R["glass"]
    tea = R["teal"]
    wht = R["white"]
    ora = R["orange"]
    ink = R["ink"]
    kur = R["kuro"]

    # Flat flush-mounted octagonal deck plate (foreshortened slightly y=3..28, x=2..29, zero tall wall!)
    c.chamfer_box(2, 3, 29, 28, stl[3], kur[1], cut=4)
    # Sunlit inner flush titanium bezel bevel (top-left light, flat on deck)
    c.chamfer_box(3, 4, 28, 27, pav[3], stl[4], cut=3)
    c.hline(6, 25, 4, stl[5])
    c.hline(6, 25, 27, stl[2])

    # 4 flush deck anchor bolts + hazard micro-ticks on top/bottom bevels
    for bx, by in [(6, 6), (25, 6), (6, 25), (25, 25)]:
        c.px(bx, by, stl[1])
        c.px(bx + 1, by, stl[5])
    for hx in (12, 15, 16, 19):
        c.px(hx, 4, ora[4])
        c.px(hx, 27, ora[3])

    # Recessed dark optical scanner glass bed (x=6..25, y=6..25)
    c.chamfer_box(6, 6, 25, 25, gls[0], stl[1], cut=2)
    c.rect(8, 7, 23, 24, ink[0])

    # Subtle cyan calibration grid & active horizontal scan line across sensor bed
    for gx in (10, 15, 16, 21):
        c.vline(gx, 7, 24, gls[1])
    for gy in (10, 15, 20):
        c.hline(7, 24, gy, gls[1])
    # Glowing cyan corner stance brackets inside sensor glass
    c.hline(8, 10, 7, gls[4])
    c.vline(7, 8, 10, gls[4])
    c.hline(21, 23, 7, gls[4])
    c.vline(24, 8, 10, gls[4])
    c.hline(8, 10, 24, gls[4])
    c.vline(7, 21, 23, gls[4])
    c.hline(21, 23, 24, gls[4])
    c.vline(24, 21, 23, gls[4])

    # Active horizontal laser scan sweep bar at y=14
    c.hline(7, 24, 14, gls[3])
    c.hline(8, 23, 14, tea[3])

    # Twin Glowing Cyan Footprint Alignment Markers (Left Foot: x=10..14, Right Foot: x=17..21, y=9..22)
    # Anatomically clear pixel footprints: toe arc + sculpted forefoot sole + separate heel pad!
    # Left footprint (arch curves inward on inner right edge x=14)
    # Toe tips (y=9)
    for tx in (11, 12, 13):
        c.px(tx, 9, tea[5])
    # Forefoot ball pad (y=10..16)
    c.rect(10, 10, 14, 15, gls[5])
    c.rect(11, 11, 13, 14, gls[6])
    c.px(11, 11, wht[6])
    c.px(10, 10, gls[3])
    c.px(14, 15, gls[3])
    c.hline(10, 13, 16, gls[4])
    # Separate left heel pad (y=18..22, x=10..13)
    c.rect(10, 18, 13, 21, gls[5])
    c.rect(11, 19, 12, 20, gls[6])
    c.hline(11, 12, 22, tea[4])

    # Right footprint (mirrored: arch curves inward on inner left edge x=17)
    # Toe tips (y=9)
    for tx in (18, 19, 20):
        c.px(tx, 9, tea[5])
    # Forefoot ball pad (y=10..16)
    c.rect(17, 10, 21, 15, gls[5])
    c.rect(18, 11, 20, 14, gls[6])
    c.px(19, 11, wht[6])
    c.px(21, 10, gls[3])
    c.px(17, 15, gls[3])
    c.hline(18, 21, 16, gls[4])
    # Separate right heel pad (y=18..22, x=18..21)
    c.rect(18, 18, 21, 21, gls[5])
    c.rect(19, 19, 20, 20, gls[6])
    c.hline(19, 20, 22, tea[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w02-sec-gate", 3, 3, "Class A", make_sec_gate),
    ("sf-w02-sec-desk", 3, 2, "Class A", make_sec_desk),
    ("sf-w02-sec-cell", 4, 3, "Class A", make_sec_cell),
    ("sf-w02-sec-cctv", 3, 2, "Class A", make_sec_cctv),
    ("sf-w02-sec-stasis", 2, 3, "Class A", make_sec_stasis),
    ("sf-w02-sec-turret", 1, 2, "Class A (hang)", make_sec_turret),
    ("sf-w02-sec-bollard", 3, 1, "Class A", make_sec_bollard),
    ("sf-w02-sec-locker", 2, 3, "Class A", make_sec_locker),
    ("sf-w02-sec-sign", 2, 2, "Class A", make_sec_sign),
    ("sf-w02-sec-scan-dc", 2, 2, "Class C (decal)", make_sec_scan_dc),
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
        "SF02 Hangar, Cargo & Outpost - Batch sf02_b07 Station Customs, Security & Brig (4x QA + 1x | hunter-gate.json)",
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
