#!/usr/bin/env python3
"""1-Pass pixel-art generator for CP03 batch cp03_b02.

World: cyberpunk_city
Wave: cp03_slum_transit_vehicles / Batch: cp03_b02
Title: 자기부상 지하철·모노레일 승강장 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top plane + front elevation,
             top-left directional lighting + luminous neon cyan/magenta/amber accents;
             Class C floor decal lies flat and walkable on ground).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# Shorthand palette aliases (all strictly from fable-city.json)
OUT = R["kuro"][0]       # #14121f deep indigo-slate outline (never #000000)
OUT_W = R["ink"][0]      # #1a1226 warm dark outline
KU = R["kuro"]           # 0..7 dark carbon steel
ST = R["steel"]          # 0..6 brushed stainless steel
KW = R["kawara"]         # 0..7 cool blue-titanium steel
AS = R["asphalt"]        # 0..5 dark rubber / gasket
GL = R["glass"]          # 0..6 tinted safety glass & bright cyan glow
CW = R["coolwhite"]      # 0..5 sleek maglev white shell
WH = R["white"]          # 0..6 pure bright LED white core
TL = R["teal"]           # 0..5 cyan-green neon pass LEDs
GR = R["green"]          # 0..5 emerald pass / vacant LEDs
BL = R["blue"]           # 0..5 electric strobe blue
NV = R["navy"]           # 0..5 midnight hologram backdrop
PK = R["pink"]           # 0..5 neon magenta line accent
RD = R["red"]            # 0..5 emergency crimson & stop X
OR = R["orange"]         # 0..5 glowing amber LED matrix
YL = R["yellow"]         # 0..5 tactile safety yellow & bright gold


# ---------------------------------------------------------------------------
# 1. cp-w03-trn-gate.png — 48x32 (3x2, Class A)
# 지하철 스마트 자동 개찰구 3연열: Bank of brushed-steel metro fare gates (3 lanes, 4 pedestals)
# ---------------------------------------------------------------------------
def make_trn_gate() -> Canvas:
    c = Canvas(3, 2)  # 48x32

    # Continuous recessed floor cable threshold mat across the 3-aisle array
    c.fill_rect(1, 23, 46, 29, AS[0])
    c.fill_rect(2, 24, 45, 28, AS[1])
    c.hline(2, 45, 24, KU[2])
    c.hline(2, 45, 29, OUT)

    # 3 aisle lanes between 4 pedestals: (8..14), (20..27), (33..39)
    lanes = [
        (8, 14, True),    # Lane 1: OPEN (cyan-green pass)
        (20, 27, True),   # Lane 2: OPEN (cyan-green pass)
        (33, 39, False),  # Lane 3: CLOSED (smart glass flaps extended)
    ]
    for lx0, lx1, is_open in lanes:
        # Walk-through floor guide plate with subtle center directional chevrons
        c.fill_rect(lx0, 18, lx1, 28, AS[1])
        c.hline(lx0, lx1, 18, KU[2])
        c.hline(lx0, lx1, 28, OUT)
        mid = (lx0 + lx1) // 2
        lead = TL[3] if is_open else RD[2]
        c.px(mid, 21, lead)
        c.px(mid - 1, 22, lead)
        c.px(mid + 1, 22, lead)
        c.px(mid, 25, lead)
        c.px(mid - 1, 26, lead)
        c.px(mid + 1, 26, lead)

        if is_open:
            # Retracted glowing cyan-edged glass flap stubs hugging pedestal walls
            c.vline(lx0, 12, 22, GL[4])
            c.px(lx0, 12, TL[5])
            c.vline(lx1, 12, 22, GL[3])
            c.px(lx1, 12, TL[4])
        else:
            # Closed translucent-style interlocking smart barrier wings
            c.fill_rect(lx0, 11, mid - 1, 23, GL[2])
            c.fill_rect(mid + 1, 11, lx1, 23, GL[1])
            c.vline(mid, 11, 23, OUT)
            # Glowing red-amber top warning edge on closed barrier flaps
            c.hline(lx0, lx1, 11, RD[4])
            c.px(mid, 11, OR[5])
            # Crisp diagonal glass highlights
            c.line(lx0 + 1, 14, lx0 + 2, 13, GL[5])
            c.line(lx0 + 1, 19, lx0 + 2, 18, GL[4])
            c.line(mid + 1, 16, mid + 2, 15, GL[4])
            c.hline(lx0, lx1, 23, GL[3])

    # 4 brushed-steel smart pedestals: (1..7), (15..19), (28..32), (40..46)
    peds = [
        (1, 7, "pass", True),
        (15, 19, "pass", True),
        (28, 32, "pass", True),
        (40, 46, "stop", False),
    ]
    for idx, (x0, x1, mode, tap_pad) in enumerate(peds):
        # Pedestal outer dark-slate silhouette (chamfered top corners)
        c.fill_rect(x0, 4, x1, 30, OUT)
        c.px(x0, 4, None)
        c.px(x1, 4, None)
        c.px(x0 + 1, 4, OUT)
        c.px(x1 - 1, 4, OUT)

        # --- 3/4 Top Deck (y = 5..12, 8px deep visible top face) ---
        c.fill_rect(x0 + 1, 5, x1 - 1, 12, ST[4])
        c.hline(x0 + 1, x1 - 1, 5, ST[6])          # top-left bright brushed highlight
        c.vline(x0 + 1, 5, 12, ST[5])              # left bevel highlight
        c.vline(x1 - 1, 6, 12, KW[3])              # right shaded bevel
        c.hline(x0 + 1, x1 - 1, 12, ST[6])         # crisp front nose ridge separating top & front

        # Back optical beam sensor window on top deck
        c.hline(x0 + 2, x1 - 2, 6, KU[1])
        c.px(x0 + 2, 6, TL[4] if mode == "pass" else RD[4])

        # Front NFC / biometric tap reader pad on top deck (y = 8..11)
        if x1 - x0 >= 6:
            c.fill_rect(x0 + 2, 8, x1 - 2, 11, GL[0])
            if tap_pad:
                c.stroke_rect(x0 + 2, 8, x1 - 2, 11, TL[4])
                c.px((x0 + x1) // 2, 9, TL[5])
                c.px((x0 + x1) // 2, 10, WH[6])
            else:
                c.stroke_rect(x0 + 2, 8, x1 - 2, 11, RD[3])
                c.px((x0 + x1) // 2, 9, OR[4])
        else:
            c.fill_rect(x0 + 1, 8, x1 - 1, 11, GL[0])
            c.hline(x0 + 1, x1 - 1, 8, TL[4])
            c.px((x0 + x1) // 2, 9, TL[5])
            c.px((x0 + x1) // 2, 10, WH[6])

        # --- Front Elevation (y = 13..29) ---
        c.hline(x0 + 1, x1 - 1, 13, KU[1])
        # Brushed steel lower pillar face
        c.fill_rect(x0 + 1, 14, x1 - 1, 27, ST[3])
        c.vline(x0 + 1, 14, 27, ST[4])
        c.vline(x1 - 1, 14, 27, KW[2])

        # Recessed OLED status indicator panel (y = 15..21)
        px0 = x0 + 1
        px1 = x1 - 1
        c.fill_rect(px0, 15, px1, 21, KU[0])
        cx = (px0 + px1) // 2
        if idx in (0, 1):
            # Glowing cyan-green downward pass arrow
            c.vline(cx, 16, 20, TL[5])
            c.px(cx, 16, WH[6])
            c.px(cx - 1, 18, TL[4])
            c.px(cx + 1, 18, TL[4])
            c.px(cx, 20, GR[5])
        elif idx == 2:
            # Pedestal 3 separates open Lane 2 (left) and closed Lane 3 (right):
            # shows Red X for Lane 3!
            c.px(cx - 1, 16, RD[4])
            c.px(cx + 1, 16, RD[4])
            c.px(cx, 18, OR[5])
            c.px(cx - 1, 20, RD[4])
            c.px(cx + 1, 20, RD[4])
        else:
            # Rightmost pedestal: amber/cyan standby bar
            c.hline(px0 + 1, px1 - 1, 17, TL[4])
            c.hline(px0 + 1, px1 - 1, 19, GL[4])

        # Brushed steel panel seam & maintenance keyhole
        c.hline(x0 + 1, x1 - 1, 23, KU[2])
        c.px(cx, 25, KU[1])

        # Heavy dark rubberized plinth base (y = 28..29)
        c.fill_rect(x0 + 1, 28, x1 - 1, 29, KU[1])
        c.px(x0 + 1, 28, KU[3])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w03-trn-tkt.png — 48x48 (3x3, Class A)
# 홀로 노선도 승차권 자동발매기: Wide backlit transit ticket kiosk with glowing metro lines
# ---------------------------------------------------------------------------
def make_trn_tkt() -> Canvas:
    c = Canvas(3, 3)  # 48x48

    # Outer cabinet silhouette (x=2..45, y=3..46)
    c.fill_rect(2, 3, 45, 46, OUT)
    c.px(2, 3, None)
    c.px(45, 3, None)
    c.px(3, 3, OUT)
    c.px(44, 3, OUT)

    # --- 3/4 Top Roof & Overhanging Canopy (y = 4..11, 8px deep top plane) ---
    c.fill_rect(3, 4, 44, 10, KW[3])
    c.hline(3, 44, 4, ST[5])
    c.vline(3, 4, 10, ST[4])
    c.vline(44, 5, 10, KW[2])
    # Top exhaust louver vents & holo-projector bar
    for vx in (7, 9, 11, 13, 35, 37, 39):
        c.hline(vx, vx + 1, 6, KU[1])
    c.fill_rect(18, 5, 30, 7, KU[1])
    c.hline(19, 29, 6, TL[4])
    # Front brow of canopy + glowing cyan marquee header (y = 10..13)
    c.hline(3, 44, 10, ST[6])
    c.fill_rect(3, 11, 44, 13, KU[1])
    c.fill_rect(5, 11, 26, 12, TL[4])
    c.hline(6, 16, 11, WH[6])
    c.fill_rect(29, 11, 42, 12, OR[4])
    c.px(31, 11, YL[5])
    c.px(35, 11, YL[5])

    # --- Recessed Upper Console Face (y = 14..30) ---
    c.fill_rect(3, 14, 44, 30, KW[2])
    c.vline(3, 14, 30, ST[4])
    c.vline(44, 14, 30, KU[1])

    # Left Wide Bay: Backlit Holographic Metro Lines Map (x = 5..29, y = 15..29)
    c.fill_rect(5, 15, 29, 29, OUT)
    c.fill_rect(6, 16, 28, 28, NV[0])
    # Subtle dark sector grid
    for gx in (11, 17, 23):
        c.vline(gx, 16, 28, NV[1])
    for gy in (20, 24):
        c.hline(6, 28, gy, NV[1])
    # Glowing color-coded metro lines:
    # 1) Cyan Maglev Line (diagonal + horizontal trunk)
    c.line(7, 26, 13, 20, TL[4])
    c.hline(13, 27, 20, GL[5])
    # 2) Neon Magenta Circle/Cross Line
    c.hline(7, 19, 23, PK[4])
    c.line(19, 23, 25, 17, PK[5])
    # 3) Amber Express Line
    c.vline(15, 17, 27, OR[4])
    c.line(15, 25, 26, 25, YL[4])
    # 4) Emerald Branch Line
    c.line(8, 18, 14, 18, GR[4])
    c.line(14, 18, 21, 27, GR[4])
    # Glowing white transfer hub nodes
    for nx, ny in ((15, 20), (15, 23), (19, 23), (13, 20), (21, 25), (25, 20)):
        c.px(nx, ny, WH[6])
    # Screen glass corner specular
    c.line(7, 17, 9, 17, GL[6])

    # Right Bay: Fare Touchscreen + NFC/QR/Cash Readers (x = 31..42, y = 15..29)
    c.fill_rect(31, 15, 42, 29, KU[1])
    # Mini fare touchscreen (y = 16..22)
    c.fill_rect(32, 16, 41, 22, GL[1])
    c.hline(33, 40, 17, GL[5])
    c.fill_rect(33, 19, 36, 21, TL[4])
    c.fill_rect(38, 19, 40, 21, OR[4])
    # Contactless IC card tap pad (y = 24..26)
    c.fill_rect(32, 24, 36, 27, GL[0])
    c.stroke_rect(32, 24, 36, 27, TL[4])
    c.px(34, 25, WH[6])
    # Bill & coin insertion slots (x = 38..41, y = 24..28)
    c.fill_rect(38, 24, 41, 25, OUT)
    c.hline(38, 41, 23, GR[4])
    c.vline(39, 27, 28, OUT)
    c.px(40, 27, YL[4])

    # --- Protruding 3/4 Waist Counter Ledge (x = 1..46, y = 31..34) ---
    c.fill_rect(1, 31, 46, 34, OUT)
    c.fill_rect(2, 31, 45, 32, ST[5])
    c.hline(2, 45, 31, CW[5])
    c.fill_rect(2, 33, 45, 34, KW[3])
    # Ticket dispenser mouth with printed white/cyan pass peeking out
    c.fill_rect(12, 33, 20, 34, OUT)
    c.hline(14, 18, 32, GR[5])
    c.fill_rect(15, 33, 17, 34, WH[6])
    # Receipt slot
    c.fill_rect(25, 33, 30, 34, OUT)

    # --- Lower Armored Service Cabinet (y = 35..46) ---
    c.fill_rect(3, 35, 44, 43, KW[2])
    c.vline(3, 35, 43, KW[4])
    c.vline(44, 35, 43, KU[1])
    # Twin service door seam & locks
    c.vline(24, 35, 43, KU[0])
    c.vline(25, 35, 43, KW[3])
    c.px(22, 39, ST[5])
    c.px(27, 39, ST[5])
    # Coin return scoop pocket on right door
    c.fill_rect(34, 37, 39, 40, KU[0])
    c.hline(34, 39, 40, ST[4])
    # Cyberpunk neon cyan/amber stripe accent across lower left panel
    c.hline(6, 20, 41, TL[4])
    c.hline(6, 13, 42, OR[4])

    # Recessed dark rubberized floor plinth (y = 44..45)
    c.fill_rect(3, 44, 44, 45, KU[1])
    c.hline(4, 43, 44, KU[0])

    return c


# ---------------------------------------------------------------------------
# 3. cp-w03-trn-scr.png — 64x48 (4x3, Class A)
# 스크린도어 안전 유리 벽체·도착 안내: Platform glass safety screen door with amber ticker
# ---------------------------------------------------------------------------
def make_trn_scr() -> Canvas:
    c = Canvas(4, 3)  # 64x48

    # Full structural frame silhouette (x=1..62, y=2..46)
    c.fill_rect(1, 2, 62, 46, OUT)

    # --- 3/4 Top Structural Transom Beam (y = 3..9, 7px deep top face) ---
    c.fill_rect(2, 3, 61, 9, ST[4])
    c.hline(2, 61, 3, ST[6])
    c.vline(2, 3, 9, ST[5])
    c.vline(61, 4, 9, KW[3])
    # Overhead power conduit & modular seam ribs every 16px
    c.fill_rect(4, 4, 59, 5, KW[2])
    c.hline(4, 59, 4, KU[2])
    for sx in (17, 31, 46):
        c.vline(sx, 3, 9, KW[2])
        c.vline(sx + 1, 3, 9, ST[5])
    c.hline(2, 61, 9, CW[4])  # sharp front top edge

    # --- Overhead Amber LED Arrival Ticker Fascia (y = 10..17) ---
    c.fill_rect(2, 10, 61, 17, KU[1])
    c.hline(2, 61, 17, KW[3])
    # Left & Right door-closing strobe lamps
    c.fill_rect(4, 12, 7, 15, RD[3])
    c.fill_rect(5, 12, 6, 14, OR[5])
    c.fill_rect(56, 12, 59, 15, RD[3])
    c.fill_rect(57, 12, 58, 14, OR[5])

    # Central LED Matrix Board (x = 10..53, y = 11..16)
    c.fill_rect(10, 11, 53, 16, OUT)
    # Cyan line badge [M1] on left of ticker
    c.fill_rect(12, 12, 17, 15, TL[4])
    c.px(13, 13, WH[6])
    c.px(15, 13, WH[6])
    c.px(15, 14, WH[6])
    # Glowing amber arrival direction chevrons `>>` + destination pixel glyphs + `02m`
    for ax in (20, 23):
        c.px(ax, 12, OR[4])
        c.px(ax + 1, 13, YL[5])
        c.px(ax, 15, OR[4])
        c.px(ax + 1, 14, OR[5])
    # Crisp amber pixel text blocks ("NEO-CTRL  02")
    glyph_cols = [27, 28, 30, 31, 33, 34, 35, 37, 38, 40, 41]
    for gx in glyph_cols:
        c.px(gx, 12, OR[5])
        c.px(gx, 14, OR[4])
    for gx in (27, 31, 34, 37, 41):
        c.px(gx, 13, YL[4])
    # Countdown digits "02" in bright gold-amber on right
    c.stroke_rect(45, 12, 47, 15, YL[4])
    c.hline(49, 51, 12, YL[5])
    c.px(51, 13, YL[4])
    c.hline(49, 51, 14, YL[5])
    c.hline(49, 51, 15, OR[4])

    # --- Structural Vertical Mullions & Sliding Safety Glass Wall (y = 18..42) ---
    c.fill_rect(2, 18, 61, 42, KW[2])

    # Heavy outer & inner door mullions
    for mx0, mx1 in ((2, 5), (17, 19), (44, 46), (58, 61)):
        c.fill_rect(mx0, 18, mx1, 42, ST[3])
        c.vline(mx0, 18, 42, ST[5])
        c.vline(mx1, 18, 42, KW[1])

    # Fixed Side Glass Panels: left (6..16) and right (47..57)
    for gx0, gx1 in ((6, 16), (47, 57)):
        c.fill_rect(gx0, 19, gx1, 41, GL[1])
        c.stroke_rect(gx0, 19, gx1, 41, KU[0])
        # Diagonal sky/neon specular streaks
        c.line(gx0 + 2, 26, gx0 + 7, 21, GL[4])
        c.line(gx0 + 3, 27, gx0 + 8, 22, GL[5])
        c.line(gx0 + 4, 37, gx0 + 8, 33, GL[3])
        # Horizontal waist safety manifest band (yellow/cyan)
        c.hline(gx0 + 1, gx1 - 1, 30, KU[1])
        c.hline(gx0 + 1, gx1 - 1, 31, TL[4])
        c.px(gx0 + 2, 31, YL[4])
        c.px(gx1 - 2, 31, YL[4])

    # Center Double Sliding Doors: left leaf (20..31) & right leaf (32..43)
    c.fill_rect(20, 18, 43, 42, KU[0])
    for lx0, lx1, is_left in ((20, 30, True), (33, 43, False)):
        c.fill_rect(lx0, 19, lx1, 41, GL[2])
        c.hline(lx0, lx1, 19, ST[4])
        c.hline(lx0, lx1, 41, ST[3])
        # Tinted inner glass window
        c.fill_rect(lx0 + 1, 21, lx1 - 1, 39, GL[1])
        # Specular streak
        c.line(lx0 + 2, 26, lx0 + 6, 22, GL[5])
        # Waist safety stripe + glowing cyan slide arrow (< and >)
        c.hline(lx0 + 1, lx1 - 1, 31, TL[3])
        midx = (lx0 + lx1) // 2
        if is_left:
            c.px(midx - 1, 29, WH[6])
            c.px(midx, 28, TL[5])
            c.px(midx, 30, TL[5])
            c.px(midx + 1, 27, TL[4])
            c.px(midx + 1, 31, TL[4])
        else:
            c.px(midx + 1, 29, WH[6])
            c.px(midx, 28, TL[5])
            c.px(midx, 30, TL[5])
            c.px(midx - 1, 27, TL[4])
            c.px(midx - 1, 31, TL[4])
    # Center rubber airlock seal + emergency red release handle
    c.fill_rect(31, 19, 32, 42, AS[0])
    c.fill_rect(29, 28, 29, 30, RD[4])

    # --- 3/4 Bottom Platform Threshold Sill & Guide Track (y = 43..45) ---
    c.fill_rect(2, 43, 61, 45, ST[4])
    c.hline(2, 61, 43, ST[6])
    c.hline(20, 43, 44, KU[0])  # sliding door guide groove
    # Yellow-amber platform edge hazard dashes along sill
    for hx in range(4, 59, 6):
        c.hline(hx, hx + 2, 45, YL[4])
        c.hline(hx + 3, hx + 5, 45, KU[1])

    return c


# ---------------------------------------------------------------------------
# 4. cp-w03-trn-bnch.png — 48x16 (3x1, Class A)
# 승강장 스테인리스 4인 대기 벤치: Sleek contoured stainless 4-seat metro bench
# ---------------------------------------------------------------------------
def make_trn_bnch() -> Canvas:
    c = Canvas(3, 1)  # 48x16

    # Subtle ground shadow under pedestal legs & central beam
    c.fill_rect(6, 14, 14, 15, OUT)
    c.fill_rect(33, 14, 41, 15, OUT)
    c.hline(14, 33, 14, AS[0])

    # Backrest continuous outer frame (x=2..45, y=1..11)
    c.fill_rect(2, 2, 45, 11, OUT)
    c.px(2, 2, None)
    c.px(45, 2, None)

    # 4 scalloped stainless steel seat bays: (4..12), (14..22), (25..33), (35..43)
    seats = [(4, 12), (14, 22), (25, 33), (35, 43)]

    # Top tubular stainless backrest rail (y = 2..5)
    c.hline(3, 44, 2, ST[6])
    c.fill_rect(3, 3, 44, 5, ST[4])
    for sx0, sx1 in seats:
        # Perforated brushed steel backrest mesh
        c.hline(sx0, sx1, 2, CW[5])
        for px in range(sx0 + 1, sx1, 2):
            c.px(px, 4, KW[2])
        c.hline(sx0, sx1, 5, KW[3])

    # --- 3/4 Horizontal Contoured Seat Pan (y = 6..10, 5px visible top seat surface) ---
    c.fill_rect(3, 6, 44, 10, ST[4])
    for sx0, sx1 in seats:
        c.hline(sx0, sx1, 6, KW[3])         # rear seat crease shadow
        c.fill_rect(sx0, 7, sx1, 8, ST[5])  # dished brushed steel seat pan
        c.hline(sx0 + 1, sx1 - 1, 8, ST[4])
        c.hline(sx0, sx1, 9, CW[5])         # bright front waterfall lip highlight
        c.hline(sx0, sx1, 10, ST[3])        # rolled front edge

    # 5 sleek curved dark-chrome armrest dividers (at x=3, 13, 23..24, 34, 44)
    arm_xs = [(3, 3), (13, 13), (23, 24), (34, 34), (44, 44)]
    for ax0, ax1 in arm_xs:
        c.fill_rect(ax0, 3, ax1, 10, KU[2])
        c.hline(ax0, ax1, 5, ST[6])   # top of curved armrest
        c.hline(ax0, ax1, 6, CW[5])
        c.hline(ax0, ax1, 10, KU[0])

    # Under-seat structural spine beam + glowing cyan ambient strip (y = 11..12)
    c.hline(3, 44, 11, OUT)
    c.hline(5, 42, 12, KU[2])
    for lx in range(7, 41, 4):
        c.hline(lx, lx + 1, 11, TL[4])

    # Twin flanged pedestal legs anchored to platform (x=8..12, x=35..39, y=12..14)
    for px0, px1 in ((8, 12), (35, 39)):
        c.fill_rect(px0, 12, px1, 14, ST[3])
        c.vline(px0, 12, 14, ST[5])
        c.vline(px1, 12, 14, KU[1])
        c.hline(px0 - 1, px1 + 1, 14, ST[4])

    return c


# ---------------------------------------------------------------------------
# 5. cp-w03-trn-sign.png — 48x32 (3x2, Class A)
# 행선지·환승 LED 천장 매달림 표지판: Illuminated subway hanging sign with lines & arrows
# ---------------------------------------------------------------------------
def make_trn_sign() -> Canvas:
    c = Canvas(3, 2)  # 48x32

    # --- Ceiling Mounting Flanges & Telescoping Suspension Rods (y = 1..8) ---
    for rx in (9, 36):
        # Ceiling anchor plate (3/4 top view)
        c.fill_rect(rx - 2, 1, rx + 4, 3, OUT)
        c.fill_rect(rx - 1, 1, rx + 3, 2, ST[4])
        c.hline(rx - 1, rx + 3, 1, ST[6])
        # Twin vertical suspension strut + power cable
        c.fill_rect(rx, 3, rx + 2, 8, OUT)
        c.vline(rx, 3, 8, ST[5])
        c.vline(rx + 1, 3, 8, KW[2])

    # --- Sign Lightbox Housing Outer Silhouette (x = 1..46, y = 8..29) ---
    c.fill_rect(1, 8, 46, 29, OUT)
    c.px(1, 8, None)
    c.px(46, 8, None)

    # --- 3/4 Top Aluminum Casing Deck (y = 9..13, 5px deep visible top plane) ---
    c.fill_rect(2, 9, 45, 13, KW[3])
    c.hline(2, 45, 9, ST[5])
    c.vline(2, 9, 13, ST[4])
    c.vline(45, 9, 13, KW[2])
    # Ribbed top stiffeners & glowing cyan trim line along front brow
    for sx in (11, 23, 36):
        c.vline(sx, 9, 12, KW[2])
        c.vline(sx + 1, 9, 12, ST[5])
    c.hline(3, 44, 12, TL[4])
    c.hline(2, 45, 13, ST[6])

    # --- Front Bezel & High-Contrast LED Display Face (y = 14..28) ---
    c.fill_rect(2, 14, 45, 28, KU[1])
    c.vline(2, 14, 28, KW[3])
    c.fill_rect(4, 15, 43, 26, NV[0])
    c.stroke_rect(3, 14, 44, 27, KU[0])

    # Section 1 (x = 5..11): Bold White/Cyan Directional Platform Arrow (down-left / straight)
    c.fill_rect(7, 17, 8, 23, WH[6])
    c.hline(5, 10, 21, WH[6])
    c.hline(6, 9, 22, CW[4])
    c.hline(7, 8, 24, TL[5])

    # Divider tick
    c.vline(12, 16, 25, KW[2])

    # Section 2 (x = 14..32): 3 Glowing Color-Coded Numbered Line Badges (1, 2, 3)
    # Line 1: Cyan badge (x=14..18, y=16..21)
    c.fill_rect(14, 16, 18, 21, TL[4])
    c.hline(14, 18, 16, GL[6])
    c.vline(16, 17, 20, WH[6])
    c.px(15, 18, WH[6])

    # Line 2: Neon Magenta badge (x=20..25, y=16..21)
    c.fill_rect(20, 16, 25, 21, PK[3])
    c.hline(20, 25, 16, PK[5])
    c.hline(22, 23, 17, WH[6])
    c.px(24, 18, WH[6])
    c.hline(22, 23, 19, WH[6])
    c.hline(22, 24, 20, WH[6])

    # Line 3: Glowing Amber badge (x=27..32, y=16..21)
    c.fill_rect(27, 16, 32, 21, OR[3])
    c.hline(27, 32, 16, YL[5])
    c.hline(29, 30, 17, WH[6])
    c.px(30, 18, WH[6])
    c.px(30, 19, WH[6])
    c.hline(29, 30, 20, WH[6])

    # Crisp illuminated destination label bars beneath badges (y = 23..25)
    c.hline(14, 24, 23, CW[5])
    c.hline(26, 32, 23, GL[5])
    c.hline(14, 29, 25, KW[5])

    # Divider tick
    c.vline(34, 16, 25, KW[2])

    # Section 3 (x = 36..42): Yellow Exit Badge & Right Transfer Arrow
    c.fill_rect(36, 17, 39, 22, YL[4])
    c.px(37, 18, OUT)
    c.vline(37, 19, 21, OUT)
    # Right arrow `->`
    c.hline(40, 42, 20, WH[6])
    c.px(41, 19, WH[6])
    c.px(41, 21, WH[6])
    c.hline(36, 42, 24, YL[4])

    # Bottom downlight diffuser strip (y = 28)
    c.hline(6, 41, 28, GL[5])
    c.hline(12, 35, 28, WH[5])

    return c


# ---------------------------------------------------------------------------
# 6. cp-w03-trn-map.png — 48x48 (3x3, Class A)
# 발광 대형 메가시티 노선 안내 보드: Freestanding glass lightbox with glowing neon districts/lines
# ---------------------------------------------------------------------------
def make_trn_map() -> Canvas:
    c = Canvas(3, 3)  # 48x48

    # --- 3/4 Top Overhanging Glare Hood Canopy (x = 2..45, y = 2..9) ---
    c.fill_rect(2, 2, 45, 9, OUT)
    c.px(2, 2, None)
    c.px(45, 2, None)
    c.fill_rect(3, 3, 44, 8, KW[3])
    c.hline(3, 44, 3, ST[6])
    c.vline(3, 3, 8, ST[5])
    c.vline(44, 4, 8, KW[2])
    # Top ribs & center sensor module
    for rx in (12, 24, 35):
        c.vline(rx, 3, 7, KW[2])
    c.fill_rect(20, 4, 27, 6, KU[1])
    c.hline(21, 26, 5, TL[4])
    c.hline(3, 44, 8, CW[5])  # front hood edge

    # --- Lightbox Main Frame (x = 3..44, y = 9..39) ---
    c.fill_rect(3, 9, 44, 39, OUT)
    # Side brushed titanium frame pillars (with 3/4 right-side cabinet thickness x=42..43)
    c.fill_rect(4, 10, 43, 38, ST[3])
    c.vline(4, 10, 38, ST[5])
    c.fill_rect(42, 10, 43, 38, KW[2])

    # Illuminated Top Header Strip (y = 10..13)
    c.fill_rect(6, 10, 41, 13, KU[0])
    c.fill_rect(7, 11, 13, 12, TL[4])
    c.hline(15, 29, 11, WH[6])
    c.hline(15, 25, 12, GL[5])
    # Digital clock in amber on top right
    c.hline(34, 39, 11, OR[5])
    c.hline(34, 39, 12, YL[4])

    # --- Large Backlit Glass Megacity Transit Map (x = 6..41, y = 15..35) ---
    c.fill_rect(6, 15, 41, 35, NV[0])
    c.stroke_rect(5, 14, 41, 36, KU[0])

    # Glowing dark megacity district blocks
    districts = [
        (8, 17, 15, 22, NV[1]),
        (18, 16, 28, 21, GL[0]),
        (31, 17, 39, 23, NV[1]),
        (8, 25, 16, 31, GL[0]),
        (20, 24, 29, 31, NV[2]),   # Central Spire District highlight
        (32, 26, 39, 31, NV[1]),
    ]
    for dx0, dy0, dx1, dy1, dcol in districts:
        c.fill_rect(dx0, dy0, dx1, dy1, dcol)

    # Winding dark-cyan Megacity Canal / River across the map
    c.line(7, 24, 17, 24, GL[1])
    c.line(17, 24, 23, 29, GL[1])
    c.line(23, 29, 40, 29, GL[1])
    c.line(7, 23, 17, 23, TL[1])

    # Neon Metro Lines Network:
    # 1) Golden-Amber Central Ring Loop
    c.stroke_rect(14, 19, 33, 29, OR[4])
    c.hline(15, 32, 19, YL[4])
    # 2) Neon Cyan North-South Maglev Spine
    c.vline(24, 16, 32, TL[5])
    c.line(24, 18, 20, 16, GL[5])
    # 3) Neon Magenta East-West Cross-City Line
    c.hline(7, 40, 25, PK[4])
    c.line(33, 25, 39, 19, PK[5])
    # 4) Emerald Harbor Express Diagonal
    c.line(9, 31, 21, 19, GR[4])
    c.line(21, 19, 37, 19, GR[5])

    # Crisp white station transfer nodes + pulsing red "YOU ARE HERE" beacon
    nodes = [(14, 19), (24, 19), (33, 19), (14, 25), (33, 25), (24, 29), (17, 23), (37, 19)]
    for nx, ny in nodes:
        c.px(nx, ny, WH[6])
    # "YOU ARE HERE" target at central hub (24, 25)
    c.fill_rect(23, 24, 25, 26, RD[4])
    c.px(24, 25, WH[6])

    # Bottom Legend Key Bar inside glass (y = 33..35)
    c.fill_rect(6, 33, 40, 35, KU[0])
    c.hline(8, 11, 34, TL[5])
    c.hline(14, 17, 34, PK[4])
    c.hline(20, 23, 34, YL[4])
    c.hline(26, 29, 34, GR[4])
    c.hline(33, 38, 34, CW[4])

    # Subtle glass surface diagonal gleam
    c.line(8, 19, 11, 16, GL[5])
    c.line(9, 20, 12, 17, GL[4])

    # Bottom frame sill (y = 37..38)
    c.hline(4, 43, 37, ST[5])
    c.hline(4, 43, 38, KW[2])

    # --- Twin Freestanding Support Pillars & 3/4 Flanged Footings (y = 39..46) ---
    # Open air gap (x = 13..34, y = 40..46) clearly distinguishes freestanding board from kiosk!
    for lx0, lx1 in ((5, 11), (36, 42)):
        c.fill_rect(lx0, 39, lx1, 45, OUT)
        c.fill_rect(lx0 + 1, 39, lx1 - 1, 43, ST[3])
        c.vline(lx0 + 1, 39, 43, ST[5])
        c.vline(lx1 - 1, 39, 43, KW[2])
        # Flanged 3/4 anchor footplate (y = 43..46)
        c.fill_rect(lx0 - 1, 43, lx1 + 1, 46, OUT)
        c.fill_rect(lx0, 44, lx1, 45, ST[4])
        c.hline(lx0, lx1, 44, ST[6])
        c.px(lx0, 45, KU[1])
        c.px(lx1, 45, KU[1])

    return c


# ---------------------------------------------------------------------------
# 7. cp-w03-trn-sos.png — 16x48 (1x3, Class A)
# 승강장 비상 호출·제세동기 기둥: Bright red-and-grey emergency intercom pillar + blue strobe
# ---------------------------------------------------------------------------
def make_trn_sos() -> Canvas:
    c = Canvas(1, 3)  # 16x48

    # --- Top Electric Blue Strobe Beacon (x = 5..10, y = 1..6) ---
    c.fill_rect(5, 1, 10, 6, NV[1])
    c.px(5, 1, None)
    c.px(10, 1, None)
    c.fill_rect(6, 2, 9, 5, BL[4])
    c.hline(6, 8, 2, BL[5])
    c.px(7, 3, WH[6])  # bright strobe core flash
    c.px(8, 3, GL[6])
    c.hline(5, 10, 6, ST[4])

    # --- Main Pillar Body Outer Silhouette (x = 3..12, y = 6..42) ---
    c.fill_rect(3, 6, 12, 42, OUT)

    # 3/4 Top Sloped Cap of Pillar (y = 7..10, 4px deep top plane)
    c.fill_rect(4, 7, 11, 10, RD[4])
    c.hline(4, 11, 7, RD[5])
    c.vline(4, 7, 10, RD[5])
    c.vline(11, 8, 10, RD[2])
    c.hline(4, 11, 10, WH[5])  # crisp chrome/white collar ring

    # Upper Crimson Emergency SOS Band (y = 11..18)
    c.fill_rect(4, 11, 11, 18, RD[3])
    c.vline(4, 11, 18, RD[4])
    c.vline(11, 11, 18, RD[1])
    # Bold white Emergency Cross / SOS emblem
    c.fill_rect(7, 13, 8, 17, WH[6])
    c.fill_rect(6, 14, 9, 16, WH[6])

    # Middle Brushed-Steel Intercom & Push-to-Talk Module (y = 19..28)
    c.hline(4, 11, 19, KU[0])
    c.fill_rect(4, 20, 11, 28, ST[4])
    c.vline(4, 20, 28, ST[5])
    c.vline(11, 20, 28, KW[2])
    # Speaker grille micro-perforations + camera eye
    c.px(6, 21, GL[0])
    c.px(7, 21, TL[5])
    for gx in (5, 7, 9):
        c.px(gx, 23, KU[1])
        c.px(gx + 1, 24, KU[1])
    # Glowing Red/Amber Emergency Call Button
    c.fill_rect(6, 25, 9, 27, KU[0])
    c.fill_rect(7, 26, 8, 27, RD[4])
    c.px(7, 26, OR[5])

    # Lower Grey Steel Body & AED Defibrillator Glass Cabinet (y = 29..41)
    c.hline(4, 11, 29, KU[1])
    c.fill_rect(4, 30, 11, 41, KW[3])
    c.vline(4, 30, 41, ST[4])
    c.vline(11, 30, 41, KW[2])
    # AED glass window (x = 5..10, y = 31..38)
    c.fill_rect(5, 31, 10, 38, KU[0])
    c.fill_rect(6, 32, 9, 37, GL[1])
    # Bright green AED kit with white heart/lightning pixel inside
    c.fill_rect(6, 33, 9, 36, GR[4])
    c.px(7, 34, WH[6])
    c.px(8, 34, GR[5])
    c.px(8, 35, WH[6])

    # Yellow-orange hazard chevron band above base (y = 39..41)
    for hx in range(4, 12):
        c.px(hx, 40, YL[4] if hx % 2 == 0 else KU[1])
        c.px(hx, 41, OR[4] if (hx + 1) % 2 == 0 else KU[1])

    # --- 3/4 Flanged Steel Anchor Base (x = 2..13, y = 42..46) ---
    c.fill_rect(2, 42, 13, 46, OUT)
    c.fill_rect(3, 43, 12, 45, ST[3])
    c.hline(3, 12, 43, ST[6])
    c.px(3, 45, KU[1])
    c.px(12, 45, KU[1])

    return c


# ---------------------------------------------------------------------------
# 8. cp-w03-trn-car.png — 80x48 (5x3, Class A)
# 자기부상 열차 선두부 차체 섹션: Aerodynamic white-and-cyan maglev train nose + LED windshield
# ---------------------------------------------------------------------------
def make_trn_car() -> Canvas:
    c = Canvas(5, 3)  # 80x48

    # Aerodynamic bullet nose profile facing LEFT (x = 2..78, y = 4..45)
    # Row-by-row left nose x-start for smooth streamlined wedge silhouette:
    def nose_x(y: int) -> int:
        if y < 4 or y > 44:
            return 80
        table = {
            4: 26,
            5: 23,
            6: 20,
            7: 18,
            8: 16,
            9: 14,
            10: 13,
            11: 11,
            12: 10,
            13: 9,
            14: 8,
            15: 7,
            16: 6,
            17: 5,
            18: 5,
            19: 4,
            20: 4,
            21: 3,
            22: 3,
            23: 3,
            24: 2,
            25: 2,
            26: 2,
            27: 2,
            28: 2,
            29: 2,
            30: 3,
            31: 3,
            32: 4,
            33: 4,
            34: 5,
            35: 6,
            36: 7,
            37: 9,
            38: 11,
            39: 13,
            40: 15,
            41: 17,
            42: 19,
            43: 21,
            44: 23,
        }
        return table[y]

    # Hover shadow along magnetic guideway bottom (y = 44..46)
    c.fill_rect(14, 44, 78, 46, OUT)
    c.hline(18, 77, 45, AS[0])

    # Fill outer silhouette with crisp dark-indigo outline
    for y in range(4, 45):
        nx = nose_x(y)
        c.hline(nx, 78, y, OUT)

    # --- 1) 3/4 Roof Plane (y = 5..17, 13px deep visible top roof!) ---
    for y in range(5, 18):
        nx = nose_x(y) + 1
        if y <= 7:
            col = CW[5]
        elif y <= 13:
            col = CW[4]
        elif y <= 15:
            col = CW[5]  # upper roof shoulder specular ridge!
        else:
            col = CW[4]
        c.hline(nx, 76, y, col)
    # Bright top-left aerodynamic spine highlight
    c.hline(25, 76, 5, WH[6])
    c.hline(13, 76, 14, WH[6])

    # Rooftop HVAC & Maglev Capacitor Pods (x = 34..74, y = 7..12)
    for px0, px1 in ((35, 52), (56, 73)):
        c.fill_rect(px0, 7, px1, 12, KW[2])
        c.hline(px0, px1, 7, ST[5])
        c.fill_rect(px0 + 1, 8, px1 - 1, 11, ST[3])
        for vx in range(px0 + 2, px1 - 1, 3):
            c.vline(vx, 9, 10, KU[1])
    # Glowing cyan high-voltage roof busbar linking the pods
    c.hline(30, 34, 9, TL[4])
    c.hline(53, 55, 9, TL[5])
    c.hline(74, 76, 9, TL[4])

    # --- 2) Fuselage Side Elevation (y = 18..37) ---
    for y in range(18, 38):
        nx = nose_x(y) + 1
        if y <= 24:
            col = CW[4]
        elif y == 25:
            col = NV[1]
        elif y in (26, 27):
            col = TL[4]  # signature neon cyan livery stripe
        elif y == 28:
            col = GL[5]  # glowing cyan stripe upper/lower sheen
        elif y == 29:
            col = NV[1]
        elif y <= 34:
            col = CW[3]
        else:
            col = CW[2]
        c.hline(nx, 76, y, col)

    # --- 3) Panoramic Wrap-Around Cockpit Canopy & Glowing LED Windshield Strip ---
    # Dark tinted aerodynamic cockpit glass tapering from nose (x=5..28, y=13..24)
    canopy_rows = [
        (13, 12, 22),
        (14, 10, 25),
        (15, 9, 27),
        (16, 8, 28),
        (17, 7, 29),
        (18, 6, 29),
        (19, 6, 29),
        (20, 5, 28),
        (21, 5, 27),
        (22, 4, 26),
        (23, 4, 24),
    ]
    for cy, cx0, cx1 in canopy_rows:
        c.hline(cx0, cx1, cy, GL[0])
        if cx1 - cx0 >= 4:
            c.hline(cx0 + 1, cx1 - 2, cy, GL[1])
    # Cockpit glass frame & structural A-pillar
    c.line(23, 13, 29, 18, KU[0])
    c.vline(29, 18, 21, KU[0])
    c.line(29, 21, 24, 24, KU[0])
    # Crisp diagonal sky reflections across panoramic windshield
    c.line(11, 21, 18, 14, GL[5])
    c.line(12, 21, 19, 14, WH[6])
    c.line(17, 22, 23, 16, GL[4])

    # Glowing LED Windshield Headlight & Nose Accent Strip wrapping beneath canopy!
    led_strip = [
        (3, 24), (4, 24), (5, 24), (6, 24), (7, 24),
        (8, 24), (9, 24), (10, 24), (11, 24), (12, 24),
        (13, 24), (14, 24), (15, 24), (16, 24), (17, 24),
        (18, 24), (19, 24), (20, 24), (21, 24), (22, 24), (23, 24),
    ]
    for lx, ly in led_strip:
        c.px(lx, ly, WH[6] if lx <= 12 else GL[6])
        c.px(lx, ly + 1, TL[5])
    # Bright nose-cone headlight core & amber marker LED
    c.fill_rect(3, 25, 6, 27, WH[6])
    c.hline(7, 10, 26, GL[6])
    c.px(11, 26, OR[5])
    c.px(12, 26, YL[5])

    # --- 4) Passenger Cabin Windows & Flush Plug-Sliding Double Door ---
    # Forward Panoramic Passenger Window (x = 33..45, y = 18..24)
    c.fill_rect(33, 18, 45, 24, KU[0])
    c.fill_rect(34, 19, 44, 23, GL[1])
    c.hline(34, 44, 19, GL[0])
    c.line(36, 23, 40, 19, GL[5])
    c.line(37, 23, 41, 19, GL[4])

    # Flush Plug-Sliding Double Door (x = 49..61, y = 18..36)
    c.stroke_rect(49, 18, 61, 36, KU[1])
    c.fill_rect(50, 19, 60, 35, CW[3])
    # Re-apply cyan livery stripe across door leaves
    c.hline(50, 60, 26, TL[4])
    c.hline(50, 60, 27, TL[4])
    c.hline(50, 60, 28, GL[5])
    c.hline(50, 60, 25, NV[1])
    c.hline(50, 60, 29, NV[1])
    # Twin door windows
    for wx0, wx1 in ((51, 53), (57, 59)):
        c.fill_rect(wx0, 20, wx1, 24, GL[1])
        c.px(wx0 + 1, 21, GL[5])
    # Center rubber door seam + glowing green boarding LED bar at top of door
    c.vline(55, 19, 35, KU[0])
    c.hline(51, 59, 18, GR[5])
    c.px(53, 31, TL[5])
    c.px(57, 31, TL[5])

    # Rear Passenger Window + LED Destination Board (x = 64..75, y = 18..24)
    c.fill_rect(64, 18, 75, 24, KU[0])
    c.fill_rect(65, 19, 74, 20, OUT)
    c.hline(66, 68, 19, TL[5])
    c.hline(70, 73, 19, OR[5])  # LED train number
    c.fill_rect(65, 21, 74, 23, GL[1])
    c.line(67, 23, 69, 21, GL[5])

    # Panel seam lines along white fuselage
    for sx in (31, 47, 63):
        c.vline(sx, 17, 36, CW[1])

    # Right end inter-car dark flexible coupling diaphragm (x = 76..78, y = 6..42)
    c.fill_rect(76, 6, 78, 42, KU[1])
    c.vline(77, 6, 42, AS[0])
    c.vline(78, 6, 42, OUT)

    # --- 5) Lower Maglev Levitation Skirt & Glowing Magnetic Coils (y = 38..43) ---
    for y in range(38, 44):
        nx = nose_x(y) + 1
        c.hline(nx, 75, y, KU[1] if y < 42 else KU[0])
    c.hline(13, 75, 38, KW[3])
    # Twin magnetic levitation bogie pods with glowing cyan flux vents
    for bx0, bx1 in ((18, 38), (52, 72)):
        c.fill_rect(bx0, 39, bx1, 43, KU[2])
        c.stroke_rect(bx0, 39, bx1, 43, OUT)
        c.hline(bx0 + 2, bx1 - 2, 41, TL[4])
        for cx in range(bx0 + 3, bx1 - 2, 4):
            c.hline(cx, cx + 1, 41, GL[6])
            c.px(cx, 42, TL[5])

    return c


# ---------------------------------------------------------------------------
# 9. cp-w03-trn-lock.png — 48x48 (3x3, Class A)
# 지하철역 코인·생체인식 물품보관함: Bank of metallic station luggage lockers + status LEDs
# ---------------------------------------------------------------------------
def make_trn_lock() -> Canvas:
    c = Canvas(3, 3)  # 48x48

    # Outer cabinet silhouette (x=2..45, y=3..46)
    c.fill_rect(2, 3, 45, 46, OUT)
    c.px(2, 3, None)
    c.px(45, 3, None)
    c.px(3, 3, OUT)
    c.px(44, 3, OUT)

    # --- 3/4 Top Brushed-Steel Cabinet Roof (y = 4..10, 7px deep top face) ---
    c.fill_rect(3, 4, 44, 10, KW[4])
    c.hline(3, 44, 4, ST[6])
    c.vline(3, 4, 10, ST[5])
    c.vline(44, 5, 10, KW[2])
    # Modular column seam grooves across top roof
    for sx in (13, 23, 34):
        c.vline(sx, 4, 9, KW[2])
        c.vline(sx + 1, 4, 9, ST[5])
    c.hline(3, 44, 10, CW[5])  # crisp front top edge

    # Top glowing neon cyan valance strip (y = 11..12)
    c.fill_rect(3, 11, 44, 12, KU[1])
    c.hline(5, 22, 11, TL[4])
    c.hline(24, 33, 11, WH[6])
    c.hline(35, 42, 11, TL[4])

    # Cabinet front chassis background (y = 13..43)
    c.fill_rect(3, 13, 44, 43, KU[1])

    def draw_locker_door(x0: int, y0: int, x1: int, y1: int, vacant: bool) -> None:
        c.fill_rect(x0, y0, x1, y1, ST[4])
        c.hline(x0, x1, y0, ST[5])
        c.vline(x0, y0, y1, ST[5])
        c.hline(x0, x1, y1, KW[2])
        c.vline(x1, y0, y1, KW[2])
        # Louver ventilation slits on upper-left of door
        for vy in (y0 + 2, y0 + 4):
            if vy < y1 - 2:
                c.hline(x0 + 2, min(x0 + 4, x1 - 3), vy, KW[2])
        # Recessed electronic latch pocket & glowing status LED on right edge
        my = (y0 + y1) // 2
        c.fill_rect(x1 - 2, my - 1, x1 - 1, my + 1, KU[0])
        led = GR[5] if vacant else RD[4]
        led2 = TL[4] if vacant else OR[4]
        c.px(x1 - 2, y0 + 2, led)
        c.px(x1 - 1, y0 + 2, led2)

    # Column 1 (x = 4..12): 3 Small Parcel Lockers
    draw_locker_door(4, 13, 12, 22, vacant=True)
    draw_locker_door(4, 24, 12, 32, vacant=False)
    draw_locker_door(4, 34, 12, 42, vacant=True)

    # Column 2 (x = 14..22): 3 Small Parcel Lockers
    draw_locker_door(14, 13, 22, 22, vacant=False)
    draw_locker_door(14, 24, 22, 32, vacant=True)
    draw_locker_door(14, 34, 22, 42, vacant=False)

    # Column 3 (x = 24..33): Central Biometric & Coin/QR Kiosk Module
    c.fill_rect(24, 13, 33, 42, KW[2])
    c.vline(24, 13, 42, KW[3])
    # Header badge
    c.fill_rect(25, 14, 32, 16, KU[0])
    c.hline(26, 31, 15, TL[5])
    # Touchscreen UI (y = 18..24)
    c.fill_rect(25, 18, 32, 24, OUT)
    c.fill_rect(26, 19, 31, 23, GL[1])
    c.hline(26, 31, 19, GL[5])
    c.fill_rect(27, 21, 28, 22, GR[4])
    c.fill_rect(30, 21, 30, 22, RD[4])
    # Glowing Biometric Palm/Fingerprint Scanner Niche (y = 26..31)
    c.fill_rect(25, 26, 32, 31, OUT)
    c.stroke_rect(26, 27, 29, 30, TL[4])
    c.px(27, 28, WH[6])
    c.px(28, 29, TL[5])
    # Coin / IC Card payment slot on right of scanner
    c.vline(31, 27, 29, OR[4])
    c.px(31, 30, YL[5])
    # Lower receipt / coin-return pocket + steel service panel (y = 33..42)
    c.fill_rect(26, 33, 31, 35, OUT)
    c.hline(26, 31, 35, ST[4])
    c.fill_rect(25, 37, 32, 42, KW[1])
    c.hline(26, 31, 39, TL[3])

    # Column 4 (x = 35..43): 2 Tall Suitcase / Carry-On Lockers
    draw_locker_door(35, 13, 43, 27, vacant=True)
    draw_locker_door(35, 29, 43, 42, vacant=False)

    # --- Recessed Heavy Kickplate Plinth (y = 44..45) ---
    c.fill_rect(3, 44, 44, 45, KU[0])
    c.hline(4, 43, 44, AS[2])
    for fx in (5, 22, 42):
        c.hline(fx, fx + 1, 45, ST[3])

    return c


# ---------------------------------------------------------------------------
# 10. cp-w03-trn-line.png — 64x16 (4x1, Class C, decal=true)
# 승강장 노란 점자블록·안전선(바닥): Walkable yellow tactile safety paving strip + edge LEDs
# ---------------------------------------------------------------------------
def make_trn_line() -> Canvas:
    c = Canvas(4, 1)  # 64x16 (horizontal seamless tileable strip, y = 2..13)

    # Top inner curb trim rail (y = 2..3) with subtle embedded cyan guide LEDs
    c.hline(0, 63, 2, KU[2])
    c.hline(0, 63, 3, AS[2])
    for lx in range(3, 64, 8):
        c.px(lx, 2, TL[2])
        c.px(lx + 1, 2, TL[4])
        c.px(lx + 1, 3, GL[4])

    # 4 square yellow tactile paving blocks (16x8 each, y = 4..11)
    c.fill_rect(0, 4, 63, 11, YL[3])
    c.hline(0, 63, 4, YL[4])   # subtle flat floor top-edge bevel
    c.hline(0, 63, 11, YL[2])  # subtle flat floor bottom-edge bevel

    for tile_idx in range(4):
        tx0 = tile_idx * 16
        # Tile mortar/grout joints between 16px blocks (seamless at x=0 / x=63)
        c.vline(tx0, 4, 11, YL[4])
        c.vline(tx0 + 15, 4, 11, YL[1])

        # 4x2 grid of tactile blister domes (점자블록 돌기) inside each 16x8 block
        for bx in (tx0 + 2, tx0 + 6, tx0 + 9, tx0 + 13):
            for by in (5, 8):
                c.px(bx, by, YL[5])          # top-left highlight of raised dome
                c.px(bx + 1, by, YL[4])
                c.px(bx, by + 1, YL[4])
                c.px(bx + 1, by + 1, YL[2])  # soft bottom-right micro-relief

    # Bottom platform-edge safety curb rail (y = 12..13) with embedded amber warning LEDs
    c.hline(0, 63, 12, AS[1])
    c.hline(0, 63, 13, KU[1])
    for lx in range(3, 64, 8):
        c.px(lx, 12, OR[4])
        c.px(lx + 1, 12, YL[5])
        c.px(lx + 2, 12, OR[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x Contact Sheet Builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("cp-w03-trn-gate", 3, 2, "Class A", make_trn_gate),
    ("cp-w03-trn-tkt", 3, 3, "Class A", make_trn_tkt),
    ("cp-w03-trn-scr", 4, 3, "Class A", make_trn_scr),
    ("cp-w03-trn-bnch", 3, 1, "Class A", make_trn_bnch),
    ("cp-w03-trn-sign", 3, 2, "Class A", make_trn_sign),
    ("cp-w03-trn-map", 3, 3, "Class A", make_trn_map),
    ("cp-w03-trn-sos", 1, 3, "Class A", make_trn_sos),
    ("cp-w03-trn-car", 5, 3, "Class A", make_trn_car),
    ("cp-w03-trn-lock", 3, 3, "Class A", make_trn_lock),
    ("cp-w03-trn-line", 4, 1, "Class C (decal)", make_trn_line),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha values {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: sprite is completely empty"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure black #000000 forbidden"
        assert rgb in allowed_rgbs, f"{name}: palette violation {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 348, 280
    pad = 16
    header_h = 46
    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * cell_h + (rows - 1) * 12

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (20, 22, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (pad, 14),
        "cyberpunk_city / cp03_slum_transit_vehicles / cp03_b02 — Maglev & Metro Platform (10 items, 4x + 1x inset)",
        fill=(226, 236, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * (cell_w + 12)
        y0 = header_h + row * (cell_h + 12)

        draw.rectangle(
            [x0, y0, x0 + cell_w - 1, y0 + cell_h - 1],
            fill=(30, 34, 48, 255),
            outline=(68, 80, 108, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), resample=Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(46, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(62, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(62, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 104, 134, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(34, 40, 54, 255),
            outline=(88, 108, 140, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("cp-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 244, 252, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(152, 170, 194, 255),
        )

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
